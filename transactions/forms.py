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
        # prepopulate the form with user's expense categories
        expense_categories = kwargs.pop("expense_categories")
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = expense_categories
        self.fields["subcategory"].queryset = Subcategory.objects.none()


class AnalyticsForm(forms.Form):
    INTERVAL_CHOICES = {"day": "Daily", "week": "Weekly", "month": "Monthly"}
    FLOW_CHOICES = {"expense": "Expense", "income": "Income", "both": "Both"}
    CHART_TYPE_CHOICES = {"line": "Line", "bar": "Bar"}

    interval = forms.ChoiceField(
        choices=INTERVAL_CHOICES, required=False, initial="month"
    )
    flow = forms.ChoiceField(choices=FLOW_CHOICES, required=False, initial="expense")
    chart_type = forms.ChoiceField(
        choices=CHART_TYPE_CHOICES, required=False, initial="bar"
    )

    def clean_interval(self):
        return self.cleaned_data.get("interval") or "month"

    def clean_flow(self):
        return self.cleaned_data.get("flow") or "expense"

    def clean_chart_type(self):
        return self.cleaned_data.get("chart_type") or "bar"

    def clean(self):
        "Uses the first choice option if invalid choice was provided."
        cleaned_data = super().clean()
        valid_params = self._get_valid_parameters()

        for key in valid_params:
            if key not in cleaned_data:
                cleaned_data[key] = valid_params[key][0]

        return cleaned_data

    def _get_valid_parameters(self):
        allowed_params = {}
        for name, field in self.fields.items():
            allowed_params[name] = [choice for choice, _ in field.choices]

        return allowed_params
