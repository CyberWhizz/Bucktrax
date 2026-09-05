from django.db import models, transaction
from django.db.models import Q
from django.db.models.functions import Now
from django.conf import settings
from django.utils import timezone


class BaseCategory(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True
    )
    name = models.CharField(max_length=50)
    is_default = models.BooleanField(default=False)

    class Meta:
        abstract = True

    def __str__(self):
        return self.name


class Category(BaseCategory):
    class CategoryType(models.TextChoices):
        EXPENSE = "expense", "Expense"
        INCOME = "income", "Income"

    type = models.CharField(
        max_length=10, choices=CategoryType, default=CategoryType.EXPENSE
    )

    class Meta:
        verbose_name_plural = "Categories"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "type", "name"], 
                name="unique_user_category"
            ),
            models.UniqueConstraint(
                fields=["type", "name"],
                condition=Q(user__isnull=True),
                name="unique_default_category",
            )
        ]

    @transaction.atomic
    def clone_for(self, user):
        "Duplicate a category with all related subcategories for a user"
        if Category.objects.filter(
            user=user, name=self.name, type=self.type
        ).exists():
            return None
        
        new_category = Category.objects.create(
            user=user, name=self.name, type=self.type)
        
        for subcategory in self.subcategories.all():
            Subcategory(
                user=user, category=new_category, name=subcategory.name).save()

        return new_category


class Subcategory(BaseCategory):
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="subcategories"
    )

    class Meta:
        verbose_name_plural = "Subcategories"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "category", "name"],
                name="unique_user_subcategory",
            ),
            models.UniqueConstraint(
                fields=["category", "name"],
                condition=Q(user__isnull=True),
                name="unique_default_subcategory",
            ),
        ]


class UserHiddenCategory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="hidden_categories",
        null=True,
        blank=True,
    )
    subcategory = models.ForeignKey(
        Subcategory,
        on_delete=models.CASCADE,
        related_name="hidden_subcategories",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name_plural = "User hidden categories"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "category"],
                condition=Q(category__isnull=False),
                name="unique_user_hidden_category",
            ),
            models.UniqueConstraint(
                fields=["user", "subcategory"],
                condition=Q(subcategory__isnull=False),
                name="unique_user_hidden_subcategory",
            ),
            models.CheckConstraint(
                condition=(
                    Q(category__isnull=True, subcategory__isnull=False) | 
                    Q(category__isnull=False, subcategory__isnull=True)
                ),
                name="one_null_per_row",
            ),
        ]

    def __str__(self):
        cat_name = getattr(self.category, "name", None) if self.category else None
        sub_name = getattr(self.subcategory, "name", None) if self.subcategory else None

        return cat_name or sub_name


# TODO
class Transaction(models.Model):
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    subcategory = models.ForeignKey(
        Subcategory, on_delete=models.SET_NULL, null=True, blank=True
    )
    category_name = models.CharField(max_length=50)
    subcategory_name = models.CharField(max_length=50)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return (
            f"category: {self.category.name if self.self.category else None}, "
            f"subcategory: {self.subcategory.name if self.self.subcategory else None}, "
            f"amount: {self.amount}, "
            f"note: {self.note}, "
            f"created_at: {self.created_at}"
        )
