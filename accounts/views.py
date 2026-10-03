from django.contrib import auth
from django.shortcuts import redirect, render

from . import forms


def register(request):
    if request.method == "POST":
        form = forms.RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth.login(request, user)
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
