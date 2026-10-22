from django import forms

from .models import Inquery


class InqueryForm(forms.ModelForm):
    class Meta:
        model = Inquery
        fields = ["email", "message"]
        widgets = {"message": forms.Textarea()}
