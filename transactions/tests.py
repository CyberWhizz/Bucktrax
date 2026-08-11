from django.test import TestCase
from django.db.models import Subquery, Prefetch
from django.db.utils import IntegrityError

from .models import Category, Subcategory, UserHiddenCategory
from django.contrib.auth import get_user_model

User = get_user_model()


class CategoryTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.table_data = {
            "housing": ["rent", "mortgage", "utilities"],
            "food": ["groceries", "dining"],
            "transportation": [
                "public_transport",
                "taxi",
                "lease",
                "gas",
                "maintenance",
            ],
            "health": [],
        }
        for cat_name, sub_names in cls.table_data.items():
            category = Category.objects.create(name=cat_name, is_default=True)
            for sub_name in sub_names:
                Subcategory(category=category, name=sub_name, is_default=True).save()

    def setUp(self):
        self.user_data = {
            "email": "example@test.com",
            "password": "test_test",
        }
        self.user = User.objects.create_user(**self.user_data)

    def test_setup_data_created(self):
        for cat_name, sub_names in self.table_data.items():
            self.assertTrue(Category.objects.filter(name=cat_name).exists())
            for sub_name in sub_names:
                self.assertTrue(Subcategory.objects.filter(name=sub_name).exists())

        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())

    def test_default_duplicate_category_rejected(self):
        with self.assertRaises(IntegrityError):
            Category.objects.create(name="housing")

    def test_default_duplicate_subcategory_rejected(self):
        category = Category.objects.get(name="housing")
        with self.assertRaises(IntegrityError):
            Subcategory(category=category, name="rent").save()

    def test_user_category_created(self):
        category = Category.objects.create(user=self.user, name="entertainment")
        self.assertIn(category, self.user.category_set.all())

    def test_user_subcategory_created(self):
        category = Category.objects.create(user=self.user, name="entertainment")
        subcategory = Subcategory.objects.create(
            user=self.user, category=category, name="gaming"
        )
        self.assertIn(subcategory, category.subcategories.all())

    def test_hide_default_category(self):
        category = Category.objects.get(name="housing")
        self.assertFalse(UserHiddenCategory.objects.filter(category=category).exists())
        UserHiddenCategory(user=self.user, category=category).save()
        self.assertTrue(category)

    def test_hide_default_subcategory(self):
        subcategory = Subcategory.objects.get(name="groceries")
        self.assertFalse(
            UserHiddenCategory.objects.filter(subcategory=subcategory).exists()
        )
        UserHiddenCategory(user=self.user, subcategory=subcategory).save()
        self.assertTrue(subcategory)

    def test_display_user_categories(self):
        category = Category.objects.get(name="housing")
        UserHiddenCategory(user=self.user, category=category).save()
        hidden_category_ids = UserHiddenCategory.objects.filter(
            user=self.user, category__isnull=False
        ).values_list("category_id", flat=True)
        displayed_user_categories = Category.objects.all().exclude(
            id__in=hidden_category_ids
        )
        self.assertTrue(displayed_user_categories.get(name="food"))
        self.assertFalse(displayed_user_categories.filter(name="housing"))

    def test_display_user_categories_and_subcategories(self):
        # first category will be fully hidden
        category1 = Category.objects.get(name="housing")
        UserHiddenCategory(user=self.user, category=category1).save()

        # second category will be visible but exclude one subcategory
        category2 = Category.objects.get(name="transportation")
        subcategory = Subcategory.objects.get(category=category2, name="taxi")
        UserHiddenCategory(user=self.user, subcategory=subcategory).save()

        hidden_category_ids = UserHiddenCategory.objects.filter(
            user=self.user, category__isnull=False
        ).values_list("category_id", flat=True)
        hidden_subcategory_ids = UserHiddenCategory.objects.filter(
            user=self.user, subcategory__isnull=False
        ).values_list("subcategory_id", flat=True)

        user_display_categories = (
            Category.objects.all()
            .exclude(id__in=hidden_category_ids)
            .prefetch_related(
                Prefetch(
                    "subcategories",
                    queryset=Subcategory.objects.all().exclude(
                        id__in=hidden_subcategory_ids
                    ),
                )
            )
        )

        # check that first category was hidden second only has one subcategory hidden
        self.assertFalse(user_display_categories.filter(name="housing").exists())
        self.assertTrue(
            user_display_categories.filter(name__in=["food", "transportation"]).exists()
        )
        self.assertNotIn(
            subcategory,
            user_display_categories.get(name="transportation").subcategories.all(),
        )
        self.assertIn(
            Subcategory.objects.get(category=category2, name="gas"),
            user_display_categories.get(name="transportation").subcategories.all(),
        )
