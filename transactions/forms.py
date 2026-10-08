from django import forms
from django.db.models import Q

from .models import Transaction
from categories.models import Subcategory


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = [
            "date",
            "flow",
            "category",
            "subcategory",
            "currency",
            "amount_original",
            "note",
        ]
        labels = {"amount_original": "Amount"}

    def __init__(self, *args, **kwargs):
        expense_categories = kwargs.pop("expense_categories")
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = expense_categories
        self.fields["subcategory"].queryset = Subcategory.objects.none()
