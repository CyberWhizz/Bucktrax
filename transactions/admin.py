from django.contrib import admin
from .models import Transaction


class TransactionAdmin(admin.ModelAdmin):
    list_display = [
        "user",
        "flow",
        "category",
        "subcategory",
        "amount_original",
        "date",
    ]


admin.site.register(Transaction, TransactionAdmin)
