from django.shortcuts import render
from django.http import HttpResponse

from .models import Category

# TODO
def transaction(request):
    categories = Category.objects.all()

    return render(
        request, "transactions/categories.html", context={"categories": categories}
    )
