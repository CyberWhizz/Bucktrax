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

from .models import Category, Subcategory, UserHiddenCategory, Transaction
from .forms import CategoryForm, SubcategoryForm, TransactionForm
from .serializers import CategorySerializer, SubcategorySerializer, TransactionSerializer


def transactions(request):
    user_categories = Category.get_categories_for(request.user)    
    user_expense_categories = user_categories.filter(type=Category.CategoryType.EXPENSE)
    user_income_categories = user_categories.filter(type=Category.CategoryType.INCOME)
    user_txs = Transaction.objects.filter(user=request.user).order_by("-date", "-id")[:10]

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
            )
        }
    )

def history(request):
    user_txs = Transaction.objects.filter(user=request.user).order_by("-date")
    paginator = Paginator(user_txs, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request, 
        "transactions/history.html", 
        context={
            "transactions": user_txs,
            "page_obj": page_obj
        }
    )

def export_transactions(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="transactions.csv"'

    writer = csv.writer(response)
    writer.writerow(["Date", "Flow", "Category", "Subcategory", "Currency", "Amount", "Note"])

    transactions = Transaction.objects.filter(user=request.user)
    for tx in transactions:
        writer.writerow([tx.date, tx.flow, tx.category, tx.subcategory, tx.currency, tx.amount_original, tx.note])

    return response


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_category(request):
    serializer = CategorySerializer(data=request.data, context={"user": request.user})
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_subcategory(request):
    serializer = SubcategorySerializer(data=request.data, context={"user": request.user})
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


def _edit_item(user, item):
    model_name = item._meta.model_name

    if item.is_default:
        # defaults are available to all users and they should not be
        # touched so we hide it and create a custom one instead
        data = {"user": user, model_name: item}
        if UserHiddenCategory.objects.filter(**data).exists():
            raise NotFound()
        UserHiddenCategory(**data).save()

        if isinstance(item, Category):
            item = item.clone_for(user)
        else:
            item.id = None
            item.user = user
            item.is_default = False
    else:
        if item.user != user:
            raise NotFound()
        
    return item

@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def edit_category(request, id):
    category = get_object_or_404(Category, id=id)     
    serializer = CategorySerializer(
        instance=category, data=request.data, partial=True, context={"user": request.user}
    )
    if serializer.is_valid():
        category = _edit_item(request.user, category) 
        serializer.instance = category  
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def edit_subcategory(request, id):
    subcategory = get_object_or_404(Subcategory, id=id)
    serializer = SubcategorySerializer(
        instance=subcategory, data=request.data, partial=True, context={"user": request.user}
    )
    if serializer.is_valid():
        subcategory = _edit_item(request.user, subcategory)
        serializer.instance = subcategory     
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

def _delete_item(user, item):  
    model_name = item._meta.model_name
    data = {"user": user, model_name: item}

    if UserHiddenCategory.objects.filter(**data).exists():
        raise NotFound()
        
    if item.is_default:
        UserHiddenCategory(**data).save()
    else:
        if user != item.user:
            raise NotFound()
        item.delete()
        
    return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_category(request, id):
    category = get_object_or_404(Category, id=id)
    return _delete_item(request.user, category)

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_subcategory(request, id):
    subcategory = get_object_or_404(Subcategory, id=id)
    return _delete_item(request.user, subcategory)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_category_choices(request, value):
    if value not in Category.CategoryType.values:
        return Response({"error": "Invalid category type"}, status=status.HTTP_400_BAD_REQUEST)
    user_categories = Category.get_categories_for(request.user).filter(type=value)
    options_data = user_categories.values("id", "name")
    return Response(options_data, status=status.HTTP_200_OK)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_subcategory_choices(request, value):
    qs = Category.get_categories_for(request.user)
    user_category = get_object_or_404(qs, id=value)
    options_data = user_category.subcategories.values("id", "name")
    return Response(options_data, status=status.HTTP_200_OK)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_transaction_data(request, id):
    tx = get_object_or_404(Transaction, id=id, user=request.user)
    tx_data = {
        "date": tx.date,
        "flow": tx.flow,
        "category": tx.category.id if tx.category else None,
        "subcategory": tx.subcategory.id if tx.subcategory else None,
        "currency": tx.currency,
        "amount": tx.amount_original,
        "note": tx.note if tx.note else None
    }
    return Response(tx_data, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_transaction(request):
    serializer = TransactionSerializer(data=request.data, context={"user": request.user})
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