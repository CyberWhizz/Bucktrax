from django.db import models

class Currency(models.TextChoices):
    USD = "USD", "USD"
    EUR = "EUR", "EUR"
    JPY = "JPY", "JPY"
    GBP = "GBP", "GBP"
    CNY = "CNY", "CNY"
    CHF = "CHF", "CHF"
    RUB = "RUB", "RUB"
