from django.shortcuts import render, redirect
from django.contrib import messages

from .forms import InqueryForm


def home(request):
    return render(request, "pages/home.html")


def about(request):
    return render(request, "pages/about.html")


def contacts(request):
    if request.method == "POST":
        form = InqueryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Thank you for contacting us. Unfortunately, our support is away but we will reply eventually.",
            )
            return redirect("pages:contacts")
        else:
            messages.error(request, form.errors)
            return render(request, "pages/contacts.html", context={"form": form})

    return render(request, "pages/contacts.html", context={"form": InqueryForm()})
