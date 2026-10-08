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

from .models import Category, Subcategory, UserHiddenCategory
from .forms import CategoryForm, SubcategoryForm
from .serializers import CategorySerializer, SubcategorySerializer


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
    serializer = SubcategorySerializer(
        data=request.data, context={"user": request.user}
    )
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
        instance=category,
        data=request.data,
        partial=True,
        context={"user": request.user},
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
        instance=subcategory,
        data=request.data,
        partial=True,
        context={"user": request.user},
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
def get_category_choices(request, type):
    if type not in Category.CategoryType.values:
        return Response(
            {"error": "Invalid category type"}, status=status.HTTP_400_BAD_REQUEST
        )
    user_categories = Category.get_categories_for(request.user).filter(type=type)
    options_data = user_categories.values("id", "name")
    return Response(options_data, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_subcategory_choices(request, id):
    qs = Category.get_categories_for(request.user)
    user_category = get_object_or_404(qs, id=id)
    options_data = user_category.subcategories.values("id", "name")
    return Response(options_data, status=status.HTTP_200_OK)
