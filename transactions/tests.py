import json

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.db.utils import IntegrityError
from django.urls import reverse

from .models import Category, Subcategory, UserHiddenCategory, Transaction
from .management.commands import populate_categories

User = get_user_model()


class BaseTest(TestCase):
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


class CategoryModelTests(BaseTest):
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
        self.assertTrue(UserHiddenCategory.objects.filter(category=category).exists())

    def test_hide_default_subcategory(self):
        subcategory = Subcategory.objects.get(name="groceries")
        self.assertFalse(
            UserHiddenCategory.objects.filter(subcategory=subcategory).exists()
        )
        UserHiddenCategory(user=self.user, subcategory=subcategory).save()
        self.assertTrue(
            UserHiddenCategory.objects.filter(subcategory=subcategory).exists())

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

    def test_display_categories_and_subcategories(self):
        # category1 category will be fully hidden
        category1 = Category.objects.get(name="housing")
        UserHiddenCategory(user=self.user, category=category1).save()

        # category2 will be visible but exclude one subcategory
        category2 = Category.objects.get(name="transportation")
        subcategory = Subcategory.objects.get(category=category2, name="taxi")
        UserHiddenCategory(user=self.user, subcategory=subcategory).save()

        self.client.login(**self.user_data)
        response = self.client.get(reverse("transactions:transactions"))
        expense_categories = response.context["expense_categories"]

        self.assertFalse(expense_categories.filter(name="housing").exists())
        self.assertTrue(
            expense_categories.filter(name__in=["food", "transportation"]).exists()
        )
        self.assertNotIn(
            subcategory,
            expense_categories.get(name="transportation").subcategories.all(),
        )
        self.assertIn(
            Subcategory.objects.get(category=category2, name="gas"),
            expense_categories.get(name="transportation").subcategories.all(),
        )

    def test_hide_category_twice_rejected(self):
        category = Category.objects.get(name="housing")
        UserHiddenCategory(user=self.user, category=category).save()
        with self.assertRaises(IntegrityError):
            UserHiddenCategory(user=self.user, category=category).save()


class CreateCategoryViewTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.url = reverse("transactions:create_category")
        self.content_type = "application/json"
        self.client.login(**self.user_data)
    
    def test_category(self):
        data = {"name": "Tourism", "type": "expense"}
        response = self.client.post(self.url, data, self.content_type)
        content = json.loads(response.content)

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            Category.objects.filter(
                id=content["id"], name=content["name"]
            ).exists()
        )

    def test_invalid_type(self):
        data = {"name": "Tourism", "type": "hacked"}
        response = self.client.post(self.url, data, self.content_type)

        self.assertEqual(response.status_code, 400)
        self.assertFalse(
            Category.objects.filter(
                name__iexact="tourism", type="hacked"
            ).exists()
        )

    def test_invalid_name(self):
        # breaking 50 char field constraint
        data = {"name": "hacked" * 100, "type": "income"}
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_not_authenticated(self):
        self.client.logout()
        data = {"name": "hacked", "type": "expense"}
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 403)

    def test_no_data(self):
        data = {}
        response = self.client.post(self.url, data, content_type=self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_invalid_data(self):
        data = "hacked"
        response = self.client.post(self.url, data, content_type=self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_duplicate_name_rejected(self):
        data = {"name": "TEST", "type": "expense"}
        self.client.post(self.url, data, self.content_type)
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_same_name_across_users_allowed(self):
        another_user = User.objects.create(email="another@dude.com", password="test9999")
        another_category = Category.objects.create(user=another_user, name="travels", type="expense")

        # another user logs in and creates the same name
        data = {"name": "travels", "type": "expense"}
        response = self.client.post(self.url, data, self.content_type)

        # two categories coexist peacefully
        self.assertEqual(response.status_code, 201)
        category = Category.objects.get(user=self.user, name="travels", type="expense")
        self.assertEqual(category.name, another_category.name)
        self.assertNotEqual(category, another_category)

    def test_same_name_as_default_rejected(self):
        # housing exists as default for all users
        data = {"name": "housing", "type": "expense"}
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 400)

        # make sure nothing was saved to db
        is_category = Category.objects.filter(user=self.user, **data).exists()
        self.assertFalse(is_category)

    def test_same_name_same_section_rejected(self):
        data = {"name": "travels", "type": "expense"}
        self.client.post(self.url, data, self.content_type)
        category = Category.objects.get(user=self.user, **data)
        self.assertTrue(category)

        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 400)
        objects = Category.objects.filter(user=self.user, **data)
        self.assertEqual(len(objects), 1)

    def test_same_name_different_section_allowed(self):
        name = "business"
        expense_data = {"name": name, "type": "expense"}
        self.client.post(self.url, expense_data, self.content_type)
        income_data = {"name": name, "type": "income"}
        self.client.post(self.url, income_data, self.content_type)

        self.assertTrue(
            Category.objects.filter(user=self.user, **expense_data).exists())
        self.assertTrue(
            Category.objects.filter(user=self.user, **income_data).exists())

    def test_same_name_after_default_deleted(self):
        data = {"name": "housing", "type": "expense"}
        category = Category.objects.get(**data, is_default=True)
        UserHiddenCategory.objects.create(user=self.user, category=category)
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 201)

class CreateSubcategoryViewTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.url = reverse("transactions:create_subcategory")
        self.content_type = "application/json"
        self.client.login(**self.user_data)

    def test_to_default_category(self):
        category = Category.objects.get(name="housing", is_default=True)
        data = {"name": "taxes", "category": category.id}
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 201)

    def test_to_custom_category(self):
        category = Category.objects.create(user=self.user, name="tourism", type="expense")
        data = {"name": "tickets", "category": category.id}
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 201)
        self.assertIn(Subcategory.objects.get(**data), category.subcategories.all())

    def test_to_another_user_category_rejected(self):
        another_user = User.objects.create(email="another@mail.com", password="test9999")
        another_category = Category.objects.create(user=another_user, name="travels", type="expense")
        data = {"name": "bookings", "category": another_category.id}
        Subcategory(user=another_user, name="bookings", category=another_category).save()

        # malicious logged in user tries to create a subcategory for another user
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_invalid_name(self):
        category = Category.objects.get(name="housing", is_default=True)
        data = {"name": "hacked" * 100, "category": category.id}
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_invalid_category_id(self):
        data = {"name": "tourism", "category": "hacked"}
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Subcategory.objects.filter(
                user=self.user, name=data["name"]
            ).exists()
        )

    def test_not_authenticated(self):
        self.client.logout()
        category = Category.objects.get(name="housing", is_default=True)
        data = {"name": "taxes", "category": category.id}
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 403)

    def test_no_data(self):
        data = {}
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_invalid_data(self):
        data = "hacked"
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_duplicate_rejected(self):
        category = Category.objects.get(name="housing", is_default=True)
        data = {"name": "rent", "category": category.id}
        self.client.post(self.url, data, self.content_type)
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_duplicate_with_different_types_allowed(self):
        expense_category = Category.objects.create(user=self.user, name="other", type="expense")
        expense_data = {"name": "gifts", "category": expense_category.id}
        response = self.client.post(self.url, expense_data, self.content_type)
        self.assertTrue(Subcategory.objects.get(category=expense_category))

        income_category = Category.objects.create(user=self.user, name="other", type="income")
        income_data = {"name": "gifts", "category": income_category.id}
        response = self.client.post(self.url, income_data, self.content_type)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Subcategory.objects.get(category=income_category))

    def test_after_default_deleted(self):
        category = Category.objects.get(name="housing", is_default=True)
        data = {"name": "rent", "category": category.id}
        category.subcategories.get(name=data["name"], is_default=True).delete()
        response = self.client.post(self.url, data, self.content_type)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Subcategory.objects.get(
            user=self.user, name=data["name"], category_id=data["category"]))


class EditCategoryViewTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.content_type = "application/json"
        self.client.login(**self.user_data)

    def test_default(self):
        category = Category.objects.get(name="housing", is_default=True)
        url = reverse("transactions:edit_category", args=[category.id])
        name = "household"
        data = {"name": name}
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 200)

        # default categories can't be edited since they are shared
        # check that original category still exists 
        # but was hidden for this specific user
        self.assertTrue(Category.objects.get(id=category.id))
        self.assertTrue(
            UserHiddenCategory.objects.get(user=self.user, category=category))

        # check that custom category was created instead
        # make sure they are not the same
        renamed_category = Category.objects.get(user=self.user, name=name)
        self.assertNotEqual(category.id, renamed_category.id)

    def test_custom(self):
        old_name = "tourism"
        category = Category.objects.create(user=self.user, name=old_name)
        url = reverse("transactions:edit_category", args=[category.id])
        new_name = "traveling"
        data = {"name": new_name}
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            Category.objects.get(user=self.user, name=new_name).id, category.id)
        self.assertTrue(Category.objects.get(user=self.user, name=new_name))
        self.assertFalse(
            Category.objects.filter(user=self.user, name=old_name).exists())

    def test_nonexistent_rejected(self):
        url = reverse("transactions:edit_category", args=[99])
        data = {"name": "traveling"}
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 404)

    def test_invalid_name(self):
        url = reverse("transactions:edit_category", args=[1])
        data = {"name": "hacked" * 100}
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_not_authenticated_rejected(self):
        url = reverse("transactions:edit_category", args=[1])
        data = {"name": "house"}
        self.client.logout()
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 403)

    def test_default_twice_rejected(self):
        url = reverse("transactions:edit_category", args=[1])
        data = {"name": "house"}
        self.client.patch(url, data, self.content_type)
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_custom_twice_allowed(self):
        category = Category.objects.create(user=self.user, name="travel")
        url = reverse("transactions:edit_category", args=[category.id])
        data = {"name": "tourism"}
        self.client.patch(url, data, self.content_type)
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 200)

    def test_of_another_user_rejected(self):
        another_user = User.objects.create(email="another@user.org", password="test1234")
        category_data = {"user": another_user, "name": "other"}
        category = Category.objects.create(**category_data)
        url = reverse("transactions:edit_category", args=[category.id])
        data = {"name": "hacked"}
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Category.objects.get(**category_data))

    def test_default_twice_unique_rejected(self):
        url = reverse("transactions:edit_category", args=[1])
        data = {"name": "other"}
        self.client.patch(url, data, self.content_type)
        another_data = {"name": "another"}
        response = self.client.patch(url, another_data, self.content_type)
        self.assertEqual(response.status_code, 404)

class EditSubcategoryViewTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.content_type = "application/json"
        self.client.login(**self.user_data)

    def test_default(self):
        name = "rent"
        subcategory = Subcategory.objects.get(name=name, is_default=True)
        url = reverse("transactions:edit_subcategory", args=[subcategory.id])
        data = {"name": "rental"}
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 200)

        hidden_category = UserHiddenCategory.objects.get(user=self.user, subcategory=subcategory)
        self.assertTrue(hidden_category)
        renamed_subcategory = Subcategory.objects.get(user=self.user, name=data["name"])
        self.assertTrue(renamed_subcategory)
        self.assertNotEqual(hidden_category.id, renamed_subcategory.id)

    def test_custom(self):
        category = Category.objects.get(name="housing", is_default=True)
        old_data = {"user": self.user, "name": "taxes", "category": category}
        subcategory = Subcategory.objects.create(**old_data)
        url = reverse("transactions:edit_subcategory", args=[subcategory.id])

        data = {"name": "other"}
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            UserHiddenCategory.objects.filter(
                user=self.user, subcategory=subcategory).exists()
            )
        new_data = {"user": self.user, "name": "other", "category": category}
        renamed_subcategory = Subcategory.objects.get(
            user=self.user, name=new_data["name"], category=category)
        self.assertEqual(subcategory.id, renamed_subcategory.id)
        
    def test_default_twice_rejected(self):
        url = reverse("transactions:edit_subcategory", args=[1])
        data = {"name": "other"}
        self.client.patch(url, data, self.content_type)
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 400)

    def test_default_twice_unique_rejected(self):
        url = reverse("transactions:edit_subcategory", args=[1])
        data = {"name": "other"}
        self.client.patch(url, data, self.content_type)
        another_data = {"name": "another"}
        response = self.client.patch(url, another_data, self.content_type)
        self.assertEqual(response.status_code, 404)

    def test_of_another_user(self):
        another_user = User.objects.create(email="another@user.com", password="test1234")
        another_data = {"user": another_user, "name": "other"}
        another_category = Subcategory.objects.create(**another_data, category_id=1)

        url = reverse("transactions:edit_subcategory", args=[another_category.id])
        data = {"name": "other"}
        response = self.client.patch(url, data, self.content_type)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Subcategory.objects.get(**another_data))
        self.assertFalse(
            Subcategory.objects.filter(user=self.user, name=data["name"]).exists())


class DeleteCategoryViewTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.login(**self.user_data)

    def test_default(self):
        category = Category.objects.get(name="housing", is_default=True)
        self.url = reverse("transactions:delete_category", args=[category.id])
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 204)
        # make sure that it was not really deleted but just hidden
        self.assertTrue(
            UserHiddenCategory.objects.get(user=self.user, category=category))

    def test_custom(self):
        category = Category.objects.create(user=self.user, name="business")
        self.url = reverse("transactions:delete_category", args=[category.id])
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 204)
        # make sure that custom is really deleted, not hidden
        self.assertFalse(Category.objects.filter(id=category.id).exists())
        self.assertFalse(UserHiddenCategory.objects.filter(
                user=self.user, category=category
            ).exists()
        )

    def test_nonexistent_rejected(self):
        self.url = reverse("transactions:delete_category", args=[99])
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 404)

    def test_not_authenticated_rejected(self):
        self.client.logout()
        self.url = reverse("transactions:delete_category", args=[1])
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 403)

    def test_of_another_user_rejected(self):
        another_user = User.objects.create(email="another@user.org", password="test1234")
        another_category = Category.objects.create(user=another_user, name="travels")
        self.url = reverse("transactions:delete_category", args=[another_category.id])
        # our logged in user tries to delete a category of another user
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Category.objects.get(user=another_user, name="travels"))

    def test_default_twice_rejected(self):
        self.url = reverse("transactions:delete_category", args=[1])
        self.client.delete(self.url)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 404)

    def test_custom_twice_rejected(self):
        category = Category.objects.create(user=self.user, name="travels")
        self.url = reverse("transactions:delete_category", args=[category.id])
        self.client.delete(self.url)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 404)

class DeleteSubcategoryViewTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.login(**self.user_data)

    def test_default(self):
        name = "rent"
        subcategory = Subcategory.objects.get(name=name, is_default=True)
        self.url = reverse("transactions:delete_subcategory", args=[subcategory.id])
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 204)
        self.assertTrue(UserHiddenCategory(user=self.user, subcategory=subcategory))
        self.assertTrue(Subcategory.objects.get(name=name, is_default=True))

    def test_custom_from_default(self):
        name = "travels"
        category = Category.objects.get(name="transportation", is_default=True)
        subcategory = Subcategory.objects.create(user=self.user, name=name, category=category)
        self.url = reverse("transactions:delete_subcategory", args=[subcategory.id])
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(UserHiddenCategory.objects.filter(
            user=self.user, subcategory=subcategory).exists())
        self.assertFalse(Subcategory.objects.filter(
            name=name, is_default=True).exists())

    def test_custom_from_custom(self):
        name = "tickets"
        category = Category.objects.create(user=self.user, name="tourism")
        subcategory = Subcategory.objects.create(user=self.user, name=name, category=category)
        self.url = reverse("transactions:delete_subcategory", args=[subcategory.id])
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(UserHiddenCategory.objects.filter(
            user=self.user, subcategory=subcategory).exists())
        self.assertFalse(Subcategory.objects.filter(
            name=name, is_default=True).exists())

    def test_nonexistant_rejected(self):
        self.url = reverse("transactions:delete_subcategory", args=[99])
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 404)

    def test_of_another_user_rejected(self):
        another_user = User.objects.create(email="another@user.org", password="test1234")
        another_category = Category.objects.create(user=another_user, name="other")
        another_subcategory = Subcategory.objects.create(
            user=another_user, name="travels", category=another_category)
        self.url = reverse("transactions:delete_subcategory", args=[another_subcategory.id])
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 404)

    def test_not_authenticated_rejected(self):
        self.client.logout()
        self.url = reverse("transactions:delete_subcategory", args=[1])
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 403)

    def test_default_twice_rejected(self):
        self.url = reverse("transactions:delete_subcategory", args=[1])
        self.client.delete(self.url)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 404)

    def test_custom_twice_rejected(self):
        subcategory = Subcategory.objects.create(
            user=self.user, name="other", category_id=1)
        self.url = reverse("transactions:delete_subcategory", args=[subcategory.id])
        self.client.delete(self.url)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 404)

class GetChoicesTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.login(**self.user_data)

    def test_category(self):
        value = "expense"
        self.url = reverse("transactions:get_category_choices", args=[value])
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

        expense_categories = Category.objects.filter(type=value)
        content = json.loads(response.content)
        self.assertEqual(
            [item.id for item in expense_categories], 
            [item["id"] for item in content]
        )

    def test_category_invalid_type_rejected(self):
        value = "hacked"
        self.url = reverse("transactions:get_category_choices", args=[value])
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 400)

    def test_subcategory(self):
        id = 1
        self.url = reverse("transactions:get_subcategory_choices", args=[id])
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

        subcategories = Subcategory.objects.filter(category_id=id)
        content = json.loads(response.content)
        self.assertEqual(
            [item.id for item in subcategories],
            [item["id"] for item in content]
        )

    def test_subcategory_invalid_id_rejected(self):
        id = 999
        self.url = reverse("transactions:get_subcategory_choices", args=[id])
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)

class CreateTransactionTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.login(**self.user_data)
        self.url = reverse("transactions:create_transaction")
        self.content_type = "application/json"
        self.data = {
            "flow": "expense",
            "category": 1,
            "subcategory": 1,
            "currency": "USD",
            "amount_original": 100,
            "note": ""
        }

    def test_default(self):
        response = self.client.post(self.url, self.data, self.content_type)
        self.assertEqual(response.status_code, 201)
        tx = Transaction.objects.get(user=self.user)
        self.assertEqual(tx.amount_original, tx.amount_base)

    # TODO
    def test_different_currency(self):
        pass

    def test_unauthorized_category_rejected(self):
        another_user = User.objects.create(email="another@mail.com", password="test9999")
        another_category = Category.objects.create(user=another_user, name="travels", type="expense")
        self.data["category"] = another_category.id
        response = self.client.post(self.url, self.data, self.content_type)
        self.assertEqual(response.status_code, 404)

    def test_unauthorized_subcategory_rejected(self):
        another_user = User.objects.create(email="another@mail.com", password="test9999")
        another_subcategory = Subcategory.objects.create(user=another_user, name="travels", category_id=1)
        self.data["subcategory"] = another_subcategory.id
        response = self.client.post(self.url, self.data, self.content_type)
        self.assertEqual(response.status_code, 404)

    def test_negative_amount_rejected(self):
        self.data["amount_original"] = -100
        response = self.client.post(self.url, self.data, self.content_type)
        self.assertEqual(response.status_code, 400)
        tx = Transaction.objects.filter(amount_original__lte=0)
        self.assertFalse(tx)

class EditTransactionTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.login(**self.user_data)
        self.content_type = "application/json"
        self.data = {
            "flow": "expense",
            "category": 1,
            "subcategory": 1,
            "currency": "USD",
            "amount_original": 100,
            "note": ""
        }

    def test_default(self):
        url_create = reverse("transactions:create_transaction")
        self.client.post(url_create, self.data, self.content_type)

        tx = Transaction.objects.get(user=self.user, amount_original=100)
        self.data["amount_original"] = 250
        url_update = reverse("transactions:edit_transaction", args=[tx.id])
        response = self.client.patch(url_update, self.data, self.content_type)

        upd_tx = Transaction.objects.get(id=tx.id)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(upd_tx.amount_original, 250)

    def test_different_currency(self):
        pass

    def test_unauthorized_rejected(self):
        data = self.data.copy()
        category = Category.objects.get(id=self.data["category"])
        data["category"] = category
        subcategory = Subcategory.objects.get(id=self.data["subcategory"])
        data["subcategory"] = subcategory
        data["amount_base"] = self.data["amount_original"]

        another_user = User.objects.create(email="another@mail.com", password="test9999")
        another_tx = Transaction.objects.create(user=another_user, **data)

        url = reverse("transactions:edit_transaction", args=[another_tx.id])
        self.data["amount_original"] = 1
        response = self.client.patch(url, self.data, self.content_type)
        self.assertEqual(response.status_code, 404)

class DeleteTransactionTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.login(**self.user_data)
        self.data = {
            "flow": "expense",
            "category": 1,
            "subcategory": 1,
            "currency": "USD",
            "amount_original": 100,
            "note": ""
        }

    def test_default(self):
        data = self.data.copy()
        data["category"] = Category.objects.get(id=self.data["category"])
        data["subcategory"] = Subcategory.objects.get(id=self.data["subcategory"])
        data["amount_base"] = data["amount_original"]
        tx = Transaction.objects.create(user=self.user, **data)
        url = reverse("transactions:delete_transaction", args=[tx.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)
