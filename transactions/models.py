from decimal import Decimal

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django.utils import timezone

from categories.models import Category, Subcategory


class Transaction(models.Model):
    class Currency(models.TextChoices):
        USD = "USD", "USD"
        EUR = "EUR", "EUR"
        JPY = "JPY", "JPY"
        GBP = "GBP", "GBP"
        CNY = "CNY", "CNY"
        CHF = "CHF", "CHF"
        RUB = "RUB", "RUB"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    flow = models.CharField(
        max_length=10,
        choices=Category.CategoryType,
        default=Category.CategoryType.EXPENSE,
    )
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    subcategory = models.ForeignKey(
        Subcategory, on_delete=models.SET_NULL, null=True, blank=True
    )
    category_name = models.CharField(max_length=50)
    subcategory_name = models.CharField(max_length=50, default="")
    currency = models.CharField(max_length=3, choices=Currency, default=Currency.USD)
    amount_original = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    amount_base = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    note = models.CharField(max_length=200, blank=True)
    date = models.DateField(default=timezone.localdate)

    def save(self, **kwargs):
        self.category_name = self.category.name if self.category else self.category_name
        self.subcategory_name = (
            self.subcategory.name if self.subcategory else self.subcategory_name
        )
        super().save(**kwargs)

    def __str__(self):
        return (
            f"category: {self.category.name if self.category else None}, "
            f"subcategory: {self.subcategory.name if self.subcategory else None}, "
            f"currency {self.currency}, "
            f"amount: {self.amount_original}, "
            f"note: '{self.note}', "
            f"date: {self.date}"
        )
