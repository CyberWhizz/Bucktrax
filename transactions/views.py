import csv

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.generics import get_object_or_404

from .models import Transaction
from .forms import TransactionForm
from .serializers import TransactionSerializer
from categories.models import Category, Subcategory
from categories.forms import CategoryForm, SubcategoryForm


def transactions(request):
    user_categories = Category.get_categories_for(request.user)
    user_expense_categories = user_categories.filter(type=Category.CategoryType.EXPENSE)
    user_income_categories = user_categories.filter(type=Category.CategoryType.INCOME)
    user_txs = Transaction.objects.filter(user=request.user).order_by("-date", "-id")[
        :10
    ]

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
                tx.category,
                tx.subcategory,
                tx.currency,
                tx.amount_original,
                tx.note,
            ]
        )

    return response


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
