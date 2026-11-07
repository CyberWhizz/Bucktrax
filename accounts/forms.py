from django import forms
from django.contrib.auth import get_user_model, authenticate
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.forms import PasswordChangeForm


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
        # call parent class to check db validate_unique() and validate_constraints() 
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        # show error only if the clean_password validation passed
        if password is not None and password != confirm_password:
            raise forms.ValidationError("Passwords don't match")

        return cleaned_data

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(password)
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])

        if commit:
            user.save()
            self.save_m2m()

        return user


class LoginForm(forms.Form):
    # add request to init so that it can be used to authenticate user
    def __init__(self, request=None, **kwargs):
        self.request = request
        super().__init__(**kwargs)

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if email and password:
            self.user = authenticate(self.request, email=email, password=password)
            if self.user is None:
                self.add_error("password", "Incorrect email or password")

        return cleaned_data

    email = forms.CharField(max_length=100, widget=forms.EmailInput)
    password = forms.CharField(max_length=100, widget=forms.PasswordInput)


class NicknameChangeForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ["display_name"]


class ChangeCurrencyForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ["currency"]


class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, user, *args, **kwargs):
        super().__init__(user, *args, **kwargs)
        self.fields["new_password1"].help_text = None
        self.fields["new_password2"].help_text = None
