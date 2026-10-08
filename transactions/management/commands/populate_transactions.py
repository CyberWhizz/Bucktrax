from django.core.management.base import BaseCommand
from accounts.models import User
from transactions.models import Transaction, Category


class Command(BaseCommand):
    help = "Populate transactions with pre-defined values"

    def add_arguments(self, parser):
        parser.add_argument("user_email", type=str)
        parser.add_argument(
            "--delete",
            action="store_true",
            help="Delete transactions instead of populating",
        )

    def handle(self, *args, **options):
        email = options["user_email"].split("=")[1]
        user = User.objects.get(email=email)

        if options["delete"]:
            Transaction.objects.filter(user=user).delete()
            self.stdout.write(f"Transactions for {email} were deleted")
            return

        categories = list(Category.get_categories_for(user))
        categories_dict = {}
        for db_value, label in Category.CategoryType.choices:
            categories_dict[db_value] = {
                cat.name: cat for cat in categories if cat.type == db_value
            }

        transactions_data = [
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["housing"],
                "subcategory": categories_dict["expense"]["housing"].subcategories.get(
                    name="rent"
                ),
                "currency": "USD",
                "amount_original": 750,
                "amount_base": 750,
                "date": "2026-06-01",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["food"],
                "subcategory": categories_dict["expense"]["food"].subcategories.get(
                    name="groceries"
                ),
                "currency": "USD",
                "amount_original": 100,
                "amount_base": 100,
                "date": "2026-06-03",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["entertainment"],
                "currency": "USD",
                "amount_original": 35,
                "amount_base": 35,
                "date": "2026-06-04",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["communication"],
                "subcategory": categories_dict["expense"][
                    "communication"
                ].subcategories.get(name="internet"),
                "currency": "USD",
                "amount_original": 50,
                "amount_base": 50,
                "date": "2026-06-10",
            },
            {
                "user": user,
                "flow": "income",
                "category": categories_dict["income"]["salary"],
                "currency": "USD",
                "amount_original": 1500,
                "amount_base": 1500,
                "date": "2026-06-10",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["food"],
                "subcategory": categories_dict["expense"]["food"].subcategories.get(
                    name="groceries"
                ),
                "currency": "USD",
                "amount_original": 230,
                "amount_base": 230,
                "date": "2026-06-15",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 20,
                "amount_base": 20,
                "date": "2026-06-17",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 17,
                "amount_base": 17,
                "date": "2026-06-18",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["entertainment"],
                "currency": "USD",
                "amount_original": 50,
                "amount_base": 50,
                "date": "2026-06-20",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["food"],
                "subcategory": categories_dict["expense"]["food"].subcategories.get(
                    name="dining"
                ),
                "currency": "USD",
                "amount_original": 62,
                "amount_base": 62,
                "date": "2026-06-20",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["housing"],
                "subcategory": categories_dict["expense"]["housing"].subcategories.get(
                    name="rent"
                ),
                "currency": "USD",
                "amount_original": 750,
                "amount_base": 750,
                "date": "2026-07-01",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["food"],
                "subcategory": categories_dict["expense"]["food"].subcategories.get(
                    name="groceries"
                ),
                "currency": "USD",
                "amount_original": 175,
                "amount_base": 175,
                "date": "2026-07-04",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["entertainment"],
                "subcategory": categories_dict["expense"][
                    "entertainment"
                ].subcategories.get(name="subscriptions"),
                "currency": "USD",
                "amount_original": 70,
                "amount_base": 70,
                "date": "2026-07-04",
            },
            {
                "user": user,
                "flow": "income",
                "category": categories_dict["income"]["salary"],
                "currency": "USD",
                "amount_original": 1500,
                "amount_base": 1500,
                "date": "2026-07-10",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["electronics"],
                "currency": "USD",
                "amount_original": 599,
                "amount_base": 599,
                "date": "2026-07-15",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 17,
                "amount_base": 17,
                "date": "2026-07-18",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["food"],
                "subcategory": categories_dict["expense"]["food"].subcategories.get(
                    name="groceries"
                ),
                "currency": "USD",
                "amount_original": 100,
                "amount_base": 100,
                "date": "2026-07-20",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 10,
                "amount_base": 10,
                "date": "2026-07-22",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 11,
                "amount_base": 11,
                "date": "2026-07-24",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["housing"],
                "subcategory": categories_dict["expense"]["housing"].subcategories.get(
                    name="rent"
                ),
                "currency": "USD",
                "amount_original": 750,
                "amount_base": 750,
                "date": "2026-08-01",
            },
            {
                "user": user,
                "flow": "income",
                "category": categories_dict["income"]["salary"],
                "currency": "USD",
                "amount_original": 1500,
                "amount_base": 1500,
                "date": "2026-08-10",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["other"],
                "currency": "USD",
                "amount_original": 220,
                "amount_base": 220,
                "date": "2026-08-10",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["food"],
                "subcategory": categories_dict["expense"]["food"].subcategories.get(
                    name="groceries"
                ),
                "currency": "USD",
                "amount_original": 250,
                "amount_base": 250,
                "date": "2026-08-12",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["food"],
                "subcategory": categories_dict["expense"]["food"].subcategories.get(
                    name="dining"
                ),
                "currency": "USD",
                "amount_original": 50,
                "amount_base": 50,
                "date": "2026-08-15",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 15,
                "amount_base": 15,
                "date": "2026-08-18",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 5,
                "amount_base": 5,
                "date": "2026-08-19",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 17,
                "amount_base": 17,
                "date": "2026-08-20",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["entertainment"],
                "currency": "USD",
                "amount_original": 35,
                "amount_base": 35,
                "date": "2026-08-25",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["communication"],
                "subcategory": categories_dict["expense"][
                    "communication"
                ].subcategories.get(name="internet"),
                "currency": "USD",
                "amount_original": 50,
                "amount_base": 50,
                "date": "2026-08-26",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["housing"],
                "subcategory": categories_dict["expense"]["housing"].subcategories.get(
                    name="rent"
                ),
                "currency": "USD",
                "amount_original": 750,
                "amount_base": 750,
                "date": "2026-09-01",
            },
            {
                "user": user,
                "flow": "income",
                "category": categories_dict["income"]["other"],
                "currency": "USD",
                "amount_original": 300,
                "amount_base": 300,
                "date": "2026-09-08",
            },
            {
                "user": user,
                "flow": "income",
                "category": categories_dict["income"]["salary"],
                "currency": "USD",
                "amount_original": 1500,
                "amount_base": 1500,
                "date": "2026-09-10",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 7,
                "amount_base": 7,
                "date": "2026-09-11",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 9,
                "amount_base": 9,
                "date": "2026-09-12",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["food"],
                "subcategory": categories_dict["expense"]["food"].subcategories.get(
                    name="groceries"
                ),
                "currency": "USD",
                "amount_original": 150,
                "amount_base": 150,
                "date": "2026-09-15",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["food"],
                "subcategory": categories_dict["expense"]["food"].subcategories.get(
                    name="dining"
                ),
                "currency": "USD",
                "amount_original": 85,
                "amount_base": 85,
                "date": "2026-09-19",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 14,
                "amount_base": 14,
                "date": "2026-09-19",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["food"],
                "subcategory": categories_dict["expense"]["food"].subcategories.get(
                    name="groceries"
                ),
                "currency": "USD",
                "amount_original": 200,
                "amount_base": 200,
                "date": "2026-09-20",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["communication"],
                "subcategory": categories_dict["expense"][
                    "communication"
                ].subcategories.get(name="internet"),
                "currency": "USD",
                "amount_original": 50,
                "amount_base": 50,
                "date": "2026-09-21",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["entertainment"],
                "subcategory": categories_dict["expense"][
                    "entertainment"
                ].subcategories.get(name="subscriptions"),
                "currency": "USD",
                "amount_original": 79,
                "amount_base": 79,
                "date": "2026-09-25",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["food"],
                "subcategory": categories_dict["expense"]["food"].subcategories.get(
                    name="dining"
                ),
                "currency": "USD",
                "amount_original": 45,
                "amount_base": 45,
                "date": "2026-09-26",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 14,
                "amount_base": 14,
                "date": "2026-09-26",
            },
            {
                "user": user,
                "flow": "expense",
                "category": categories_dict["expense"]["transport"],
                "subcategory": categories_dict["expense"][
                    "transport"
                ].subcategories.get(name="taxi"),
                "currency": "USD",
                "amount_original": 25,
                "amount_base": 25,
                "date": "2026-09-28",
            },
        ]

        for tx in transactions_data:
            Transaction.objects.create(**tx)

        self.stdout.write(f"Transactions for {email} were created")
