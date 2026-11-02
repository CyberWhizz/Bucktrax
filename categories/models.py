from django.db import models, transaction
from django.db.models import Q, Prefetch
from django.conf import settings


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

    def __repr__(self):
        user = "system" if not self.user else self.user
        return f"id {self.id} '{self.name}' by {user}"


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
                fields=["user", "type", "name"], name="unique_user_category"
            ),
            models.UniqueConstraint(
                fields=["type", "name"],
                condition=Q(user__isnull=True),
                name="unique_default_category",
            ),
        ]

    @transaction.atomic
    def clone_for(self, user):
        "Duplicate a category with all related subcategories for a user"
        if Category.objects.filter(user=user, name=self.name, type=self.type).exists():
            return None

        new_category = Category.objects.create(
            user=user, name=self.name, type=self.type
        )

        allowed_subcategory = Q(user=user) | Q(user__isnull=True)
        for subcategory in self.subcategories.filter(allowed_subcategory):
            Subcategory(user=user, category=new_category, name=subcategory.name).save()

        return new_category

    @classmethod
    def get_categories_for(cls, user):
        "Gets user categories with subcategories prefetched"

        hidden_category_ids = UserHiddenCategory.get_hidden_categories_for(user)
        hidden_subcategory_ids = UserHiddenCategory.get_hidden_subcategories_for(user)

        user_categories = (
            Category.objects.filter(Q(user=user) | Q(user__isnull=True))
            .exclude(id__in=hidden_category_ids)
            .prefetch_related(
                Prefetch(
                    "subcategories",
                    queryset=Subcategory.objects.filter(
                        Q(user=user) | Q(user__isnull=True)
                    )
                    .exclude(id__in=hidden_subcategory_ids)
                    .order_by("id"),
                )
            )
            .order_by("id")
        )

        return user_categories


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

    @classmethod
    def get_hidden_categories_for(cls, user):
        ids = UserHiddenCategory.objects.filter(
            user=user, category__isnull=False
        ).values_list("category_id", flat=True)

        return ids

    @classmethod
    def get_hidden_subcategories_for(cls, user):
        ids = UserHiddenCategory.objects.filter(
            user=user, subcategory__isnull=False
        ).values_list("subcategory_id", flat=True)

        return ids

    def __str__(self):
        cat_name = getattr(self.category, "name", None) if self.category else None
        sub_name = getattr(self.subcategory, "name", None) if self.subcategory else None

        return cat_name or sub_name
