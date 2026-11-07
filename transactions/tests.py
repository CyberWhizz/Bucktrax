from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Transaction
from categories.models import Category, Subcategory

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
        Category.objects.all().delete()

        for cat_name, sub_names in cls.table_data.items():
            category = Category.objects.create(name=cat_name, is_default=True)
            for sub_name in sub_names:
                Subcategory(category=category, name=sub_name, is_default=True).save()

    def setUp(self):
        self.user_data = {
            "user": {
                "email": "example@test.com",
                "password": "test_test",
            },
            "another_user": {"email": "another@mail.com", "password": "test9999"},
        }
        self.user = User.objects.create_user(**self.user_data["user"])
        self.another_user = User.objects.create_user(**self.user_data["another_user"])


class CreateTransactionTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.login(**self.user_data["user"])
        self.url = reverse("transactions:create")
        self.content_type = "application/json"
        self.category = Category.objects.first()
        self.data = {
            "flow": "expense",
            "category": self.category.id,
            "subcategory": self.category.subcategories.first().id,
            "currency": "USD",
            "amount_original": 100,
            "note": "",
        }

    def test_default(self):
        response = self.client.post(self.url, self.data, self.content_type)
        self.assertEqual(response.status_code, 201)
        tx = Transaction.objects.get(user=self.user)
        self.assertEqual(tx.amount_original, tx.amount_base)

    def test_without_subcategory_accepted(self):
        self.data.pop("subcategory")
        response = self.client.post(self.url, self.data, self.content_type)
        self.assertEqual(response.status_code, 201)
        tx = Transaction.objects.get(user=self.user)
        self.assertEqual(tx.amount_original, tx.amount_base)

    def test_without_category_rejected(self):
        self.data.pop("category")
        response = self.client.post(self.url, self.data, self.content_type)
        self.assertEqual(response.status_code, 400)
        tx = Transaction.objects.filter(user=self.user)
        self.assertFalse(tx)

    def test_unauthorized_category_rejected(self):
        another_category = Category.objects.create(
            user=self.another_user, name="travels", type="expense"
        )
        self.data["category"] = another_category.id
        response = self.client.post(self.url, self.data, self.content_type)
        self.assertEqual(response.status_code, 404)

    def test_unauthorized_subcategory_rejected(self):
        another_subcategory = Subcategory.objects.create(
            user=self.another_user, name="travels", category_id=self.category.id
        )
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
        self.client.login(**self.user_data["user"])
        self.content_type = "application/json"
        category = Category.objects.first()
        self.data = {
            "flow": "expense",
            "category_id": category.id,
            "subcategory_id": category.subcategories.first().id,
            "category_name": "",
            "currency": "USD",
            "amount_original": 100,
            "amount_base": 100,
            "note": "",
        }

    def test_default(self):
        tx = Transaction.objects.create(user=self.user, **self.data)
        url_update = reverse("transactions:edit", args=[tx.id])
        data = {"note": "test"}
        response = self.client.patch(url_update, data, self.content_type)

        upd_tx = Transaction.objects.get(id=tx.id)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(upd_tx.note, "test")

    def test_unauthorized_rejected(self):
        another_tx = Transaction.objects.create(user=self.another_user, **self.data)

        # original logged in user tries to edit it
        url = reverse("transactions:edit", args=[another_tx.id])
        self.data["amount_original"] = 1
        response = self.client.patch(url, self.data, self.content_type)
        self.assertEqual(response.status_code, 404)


class DeleteTransactionTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.login(**self.user_data["user"])
        category = Category.objects.first()

        self.data = {
            "flow": "expense",
            "category_id": category.id,
            "subcategory_id": category.subcategories.first().id,
            "category_name": "",
            "currency": "USD",
            "amount_original": 100,
            "amount_base": 100,
            "note": "",
        }

    def test_default(self):
        tx = Transaction.objects.create(user=self.user, **self.data)
        url = reverse("transactions:delete", args=[tx.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Transaction.objects.filter(id=tx.id))

    def test_unauthorized_rejected(self):
        another_tx = Transaction.objects.create(user=self.another_user, **self.data)
        url = reverse("transactions:delete", args=[another_tx.id])
        response = self.client.delete(url, self.data)
        self.assertEqual(response.status_code, 404)
