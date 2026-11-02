from django import forms

from .models import Inquiry


class InqueryForm(forms.ModelForm):
    class Meta:
        model = Inquiry
        fields = ["email", "message"]
        widgets = {"message": forms.Textarea()}
