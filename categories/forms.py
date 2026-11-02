from django import forms
from django.db.models import Q

from .models import Category, Subcategory, UserHiddenCategory


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "type"]
        widgets = {"type": forms.HiddenInput()}


class SubcategoryForm(forms.ModelForm):
    class Meta:
        model = Subcategory
        fields = ["name", "category"]
        widgets = {"category": forms.HiddenInput()}
