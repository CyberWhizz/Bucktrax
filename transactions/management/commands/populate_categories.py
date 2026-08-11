from django.core.management.base import BaseCommand, CommandError
from transactions.models import Category, Subcategory

DEFAULT_CATEGORIES_MAP = {
    "housing": {
        "type": "expense",
        "subcategories": ["rent", "mortgage", "utilities", "maintenance", "furniture"]
    },
    "food": {
        "type": "expense",
        "subcategories": ["groceries", "dining"]
    },
    "transport": {
        "type": "expense",
        "subcategories": ["public_transport", "taxi", "lease", "gas", "maintenance"]
    },
    "entertainment": {
        "type": "expense",
        "subcategories": ["subscriptions"]
    },
    "communication": {
        "type": "expense",
        "subcategories": ["internet", "mobile"]
    },
    "electronics": {
        "type": "expense",
        "subcategories": []
    },
    "health": {
        "type": "expense",
        "subcategories": []
    },
    "other": {
        "type": "expense",
        "subcategories": []
    },
    "salary": {
        "type": "income",
        "subcategories": []
    },
    "other": {
        "type": "income",
        "subcategories": []
    }
}


class Command(BaseCommand):
    help = "Populates categories with default values"

    def handle(self, *args, **options):
        Category.objects.all().delete()

        for cat_name, cat_data in DEFAULT_CATEGORIES_MAP.items():
            type = cat_data["type"]
            category = Category.objects.create(name=cat_name, type=type)
            sub_names = cat_data["subcategories"]
            if sub_names is not None:
                for sub_name in sub_names:
                    Subcategory(category=category, name=sub_name).save()

        self.stdout.write("Categories were recreated.")
