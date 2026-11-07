from django.contrib import auth, messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.contrib.sites.shortcuts import get_current_site
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.views.decorators.http import require_POST
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm

from . import forms
from .models import User
from .tokens import email_confirmation_token


def register(request):
    if request.method == "POST":
        form = forms.RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth.login(request, user)
            _send_confirmation_email(request, user)
            return redirect("transactions:transactions")
    else:
        form = forms.RegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


def login(request):
    if request.method == "POST":
        form = forms.LoginForm(request, data=request.POST)
        if form.is_valid():
            auth.login(request, form.user)
            return redirect("transactions:transactions")
    else:
        form = forms.LoginForm()

    return render(request, "accounts/login.html", {"form": form})


def logout(request):
    auth.logout(request)
    return redirect("pages:home")


@login_required
def settings(request):
    return render(
        request,
        "accounts/settings.html",
        context={
            "nickname_form": forms.NicknameChangeForm(
                initial={"display_name": request.user.display_name}
            ),
            "password_form": forms.CustomPasswordChangeForm(request.user),
            "currency_form": forms.ChangeCurrencyForm(
                initial={"currency": request.user.currency}
            )
        },
    )


@login_required
def change_nickname(request):
    if request.method == "POST":
        form = forms.NicknameChangeForm(request.POST)
        if form.is_valid():
            request.user.display_name = form.cleaned_data["display_name"]
            request.user.save()
        else:
            messages.error(request, form.errors)

    return redirect("accounts:settings")


@login_required
def change_currency(request):
    if request.method == "POST":
        form = forms.ChangeCurrencyForm(request.POST)
        if form.is_valid():
            request.user.currency = form.cleaned_data["currency"]
            request.user.save()
        else:
            messages.error(request, form.errors)

    return redirect("accounts:settings")    


@login_required
def change_password(request):
    if request.method == "POST":
        form = forms.CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            form.save()
        else:
            messages.error(request, form.errors)

    return redirect("accounts:settings")


@login_required
@require_POST
def delete(request):
    request.user.delete()
    return redirect("pages:home")


def confirm_email(request, uidb64, token):
    # solution borrowed and adapted from
    # https://pythonguides.com/django-user-registration-with-email-confirmation/
    user = _get_user_from_uidb64(uidb64)

    if user and email_confirmation_token.check_token(user, token):
        user.is_email_confirmed = True
        user.save()
        auth.login(request, user)
        return redirect("pages:home")
    else:
        return render(request, "accounts/token_invalid.html")
    

def reset_password(request):
    if request.method == "POST":
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            subject = "accounts/password_reset_subject.txt"
            body = "accounts/password_reset_email.txt"
            form.save(
                request=request,
                subject_template_name=subject,
                email_template_name=body,
                from_email="noreply@bucktrax.com",
            )

        return redirect("accounts:reset_password_sent")

    return render(
        request, "accounts/password_reset.html", context={"form": PasswordResetForm()}
    )


def reset_password_sent(request):
    return render(request, "accounts/password_reset_sent.html")


def reset_password_confirm(request, uidb64, token):
    user = _get_user_from_uidb64(uidb64)

    if not (user and default_token_generator.check_token(user, token)):
        return render(request, "accounts/token_invalid.html")

    context = {"form": SetPasswordForm(user)}

    if request.method == "POST":
        form = SetPasswordForm(user, request.POST)
        if form.is_valid():
            form.save()
            auth.login(request, user)
            return redirect("pages:home")
        else:
            context = {"form": form}

    return render(request, "accounts/password_reset_confirm.html", context=context)


def _get_user_from_uidb64(uidb64):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(id=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    return user


def _send_confirmation_email(request, user):
    subject = "Activate your BuckTrax account"
    current_site = get_current_site(request)
    token = email_confirmation_token.make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.id))
    link = f"http://{current_site.domain}/confirm/{uid}/{token}/"
    message = (
        "Hello,\nPlease confirm your email to activate your account\n"
        f"Confirmation link: {link}\n"
        "If it wasn't you please ignore this message."
    )

    send_mail(subject, str(message), "noreply@bucktrax.com", [user])
    