import json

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


class CreateTransactionTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.login(**self.user_data)
        self.url = reverse("transactions:create")
        self.content_type = "application/json"
        self.data = {
            "flow": "expense",
            "category": 1,
            "subcategory": 1,
            "currency": "USD",
            "amount_original": 100,
            "note": "",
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
        another_user = User.objects.create(
            email="another@mail.com", password="test9999"
        )
        another_category = Category.objects.create(
            user=another_user, name="travels", type="expense"
        )
        self.data["category"] = another_category.id
        response = self.client.post(self.url, self.data, self.content_type)
        self.assertEqual(response.status_code, 404)

    def test_unauthorized_subcategory_rejected(self):
        another_user = User.objects.create(
            email="another@mail.com", password="test9999"
        )
        another_subcategory = Subcategory.objects.create(
            user=another_user, name="travels", category_id=1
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
        self.client.login(**self.user_data)
        self.content_type = "application/json"
        self.data = {
            "flow": "expense",
            "category": 1,
            "subcategory": 1,
            "currency": "USD",
            "amount_original": 100,
            "note": "",
        }

    def test_default(self):
        url_create = reverse("transactions:create")
        self.client.post(url_create, self.data, self.content_type)

        tx = Transaction.objects.get(user=self.user, amount_original=100)
        self.data["amount_original"] = 250
        url_update = reverse("transactions:edit", args=[tx.id])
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

        another_user = User.objects.create(
            email="another@mail.com", password="test9999"
        )
        another_tx = Transaction.objects.create(user=another_user, **data)

        url = reverse("transactions:edit", args=[another_tx.id])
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
            "note": "",
        }

    def test_default(self):
        data = self.data.copy()
        data["category"] = Category.objects.get(id=self.data["category"])
        data["subcategory"] = Subcategory.objects.get(id=self.data["subcategory"])
        data["amount_base"] = data["amount_original"]
        tx = Transaction.objects.create(user=self.user, **data)
        url = reverse("transactions:delete", args=[tx.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)
