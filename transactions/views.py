import csv

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.management import call_command
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render, redirect
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import get_object_or_404

from . import services
from .models import Transaction
from .forms import AnalyticsForm, TransactionForm
from .serializers import TransactionSerializer
from categories.models import Category
from categories.forms import CategoryForm, SubcategoryForm


@login_required
def transactions(request):
    user_categories = Category.get_categories_for(request.user)
    user_expense_categories = user_categories.filter(type=Category.CategoryType.EXPENSE)
    user_income_categories = user_categories.filter(type=Category.CategoryType.INCOME)
    user_txs = Transaction.objects.filter(
        user=request.user
    ).order_by("-date", "-id")[:10]

    return render(
        request,
        "transactions/transactions.html",
        context={
            "expense_categories": user_expense_categories,
            "income_categories": user_income_categories,
            "transactions": user_txs,
            "category_form": CategoryForm(),
            "subcategory_form": SubcategoryForm(),
            "transaction_form": TransactionForm(
                expense_categories=user_expense_categories,
            ),
        },
    )


@login_required
def history(request):
    user_txs = Transaction.objects.filter(user=request.user).order_by("-date")
    paginator = Paginator(user_txs, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "transactions/history.html",
        context={"transactions": user_txs, "page_obj": page_obj},
    )


@login_required
def export_transactions(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="transactions.csv"'

    writer = csv.writer(response)
    writer.writerow(
        ["Date", "Flow", "Category", "Subcategory", "Currency", "Amount", "Note"]
    )

    transactions = Transaction.objects.filter(user=request.user)
    for tx in transactions:
        writer.writerow(
            [
                tx.date,
                tx.flow,
                tx.category_name,
                tx.subcategory_name,
                tx.currency,
                tx.amount_original,
                tx.note,
            ]
        )

    return response


@login_required
def show_analytics(request):
    DEFAULTS = {"interval": "month", "flow": "expense", "chart_type": "bar"}
    data = request.GET or DEFAULTS
    form = AnalyticsForm(data)
    form.full_clean()

    interval = form.cleaned_data.get("interval")
    flow = form.cleaned_data.get("flow")
    chart_type = form.cleaned_data.get("chart_type")

    display_interval = AnalyticsForm.INTERVAL_CHOICES[interval]
    titles_dict = {
        "expense": f"{display_interval} Expenses",
        "income": f"{display_interval} Incomes",
        "both": f"{display_interval} Cash Flow",
    }

    series = services.calculate_totals(request.user, interval, flow)
    dtick = "M1" if interval == "month" else None
    fig_main = services.build_chart(series, chart_type, dtick, titles_dict[flow])

    pie_data = services.calculate_pie_total(request.user, flow)
    labels = [row["category_name"] for rows in pie_data for row in rows]
    values = [row["total"] for rows in pie_data for row in rows]
    fig_pie = services.build_pie_chart(labels, values, titles_dict[flow])

    if interval == "month" and flow == "both":
        projected_data = services.project_savings(series)
        fig_projected = services.build_projected_chart(projected_data)
    else:
        fig_projected = services.build_placeholder_chart()

    return render(
        request,
        "transactions/analytics.html",
        context={
            "fig_main": fig_main,
            "fig_pie": fig_pie,
            "fig_projected": fig_projected,
            "form": form,
        },
    )


@login_required
def populate_transactions(request):
    if Transaction.objects.filter(user=request.user):
        return redirect("transactions:transactions")

    try:
        call_command("populate_transactions", request.user.email)
    except KeyError:
        messages.error(
            request, 
            "Generation failed. Some default categories/subcategories missing."
        )

    return redirect("transactions:transactions")


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_transaction(request):
    serializer = TransactionSerializer(
        data=request.data, context={"user": request.user}
    )
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def edit_transaction(request, id):
    tx = get_object_or_404(Transaction, id=id, user=request.user)
    serializer = TransactionSerializer(
        instance=tx, data=request.data, partial=True, context={"user": request.user}
    )
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_transaction(request, id):
    tx = get_object_or_404(Transaction, id=id, user=request.user)
    tx.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_transaction_data(request, id):
    tx = get_object_or_404(Transaction, id=id, user=request.user)
    tx_data = {
        "date": tx.date,
        "flow": tx.flow,
        "category": tx.category.id if tx.category else None,
        "category_name": tx.category_name,
        "subcategory": tx.subcategory.id if tx.subcategory else None,
        "subcategory_name": tx.subcategory_name,
        "currency": tx.currency,
        "amount": tx.amount_original,
        "note": tx.note if tx.note else None,
    }
    return Response(tx_data, status=status.HTTP_200_OK)
