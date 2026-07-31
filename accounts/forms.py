from django import forms
from django.contrib.auth import get_user_model, authenticate
from django.contrib.auth.password_validation import validate_password


class RegistrationForm(forms.ModelForm):
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Repeat password"})
    )

    class Meta:
        model = get_user_model()
        fields = ["email", "password"]
        widgets = {
            "email": forms.EmailInput(attrs={"placeholder": "example@email.com"}),
            "password": forms.PasswordInput(
                attrs={"placeholder": "Minimum 8 characters"}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        # show error only if the clean_password validation passed
        if password is not None and password != confirm_password:
            raise forms.ValidationError("Passwords don't match")

        return cleaned_data

    def clean_password(self):
        password = self.cleaned_data["password"]

        try:
            validate_password(password)
        except forms.ValidationError as error:
            raise forms.ValidationError(error)

        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])

        if commit:
            user.save()
            self.save_m2m()

        return user


class LoginForm(forms.Form):
    def __init__(self, request=None, **kwargs):
        self.request = request
        super().__init__(**kwargs)

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data["email"]
        password = cleaned_data["password"]
        self.user = authenticate(self.request, email=email, password=password)

        if self.user is None:
            self.add_error("password", "Incorrect email or password")

        return cleaned_data

    email = forms.CharField(max_length=100)
    password = forms.CharField(max_length=100, widget=forms.PasswordInput)
