from django.core.management.base import BaseCommand, CommandError
from transactions.models import Category, Subcategory

DEFAULT_CATEGORIES_MAP = [
    {
        "name": "housing",
        "type": "expense",
        "subcategories": ["rent", "mortgage", "utilities", "maintenance", "furniture"],
    },
    {
        "name": "food", 
        "type": "expense", 
        "subcategories": ["groceries", "dining"]
    },
    {
        "name": "transport",
        "type": "expense",
        "subcategories": ["public transport", "taxi", "lease", "gas", "maintenance"],
    },
    {
        "name": "entertainment",
        "type": "expense", 
        "subcategories": ["subscriptions"]},
    {
        "name": "communication",
        "type": "expense", 
        "subcategories": ["internet", "mobile"]},
    {
        "name": "electronics",
        "type": "expense", 
        "subcategories": []
    },
    {
        "name": "health",
        "type": "expense", 
        "subcategories": []
    },
    {
        "name": "other",
        "type": "expense", 
        "subcategories": []
    },
    {
        "name": "salary",
        "type": "income", 
        "subcategories": []
    },
    {
        "name": "other",
        "type": "income", 
        "subcategories": []
    },
]


class Command(BaseCommand):
    help = "Populates categories with default values"

    def handle(self, *args, **options):
        Category.objects.all().delete()

        for cat_data in DEFAULT_CATEGORIES_MAP:
            name = cat_data["name"]
            type = cat_data["type"]
            category = Category.objects.create(name=name, type=type, is_default=True)
            subcat_names = cat_data["subcategories"]
            if subcat_names:
                for subcat_name in subcat_names:
                    Subcategory(category=category, name=subcat_name, is_default=True).save()

        self.stdout.write("Categories were recreated.")
