from django import forms
from django.db.models import Q

from .models import Category, Subcategory, UserHiddenCategory, Transaction


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "type"]
        widgets = {"type": forms.HiddenInput()}

    def clean_name(self):
        return self.cleaned_data["name"].lower()

    def clean(self):
        super().clean()

        user = self.instance.user
        name = self.cleaned_data.get("name")
        type = self.instance.type

        if user and name and type:
            categories = Category.objects.filter(
                Q(user=user) | Q(user__isnull=True), name=name, type=type)

            for category in categories:
                if category.is_default:
                    is_hidden = UserHiddenCategory.objects.filter(
                        user=user, category=category
                    ).exists()
                    if not is_hidden:
                        self.add_error(
                            "name", f"The category name already exists in the {type}s section")
                else:
                    self.add_error(
                        "name", f"The category name already exists in the {type}s section")

        return self.cleaned_data


class SubcategoryForm(forms.ModelForm):
    class Meta:
        model = Subcategory
        fields = ["name", "category"]
        widgets = {"category": forms.HiddenInput()}

    def clean_name(self):
        return self.cleaned_data["name"].lower()

    def clean(self):
        super().clean()

        user = self.instance.user
        name = self.cleaned_data.get("name")
        category_id = self.cleaned_data.get("category")

        if user and name and category_id:
            subcategories = Subcategory.objects.filter(
                Q(user=user) | Q(user__isnull=True), name=name, category_id=category_id)

            for subcategory in subcategories:
                if subcategory.is_default:
                    is_hidden = UserHiddenCategory.objects.filter(
                        user=user, subcategory=subcategory
                    ).exists()
                    if not is_hidden:
                        self.add_error(
                            "name", f"The subcategory name already exists in this category")
                else:
                    self.add_error(
                        "name", f"The subcategory name already exists in this category")

        return self.cleaned_data

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ["date", "flow", "category", "subcategory", "currency", "amount_original", "note"]
        labels = {"amount_original": "Amount"}

    def __init__(self, *args, **kwargs):
        expense_categories = kwargs.pop("expense_categories")
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = expense_categories
        self.fields["subcategory"].queryset = Subcategory.objects.none()