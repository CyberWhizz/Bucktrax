from django.db import migrations
from django.core.management import call_command


def populate_categories(apps, schema_editor):
    call_command("populate_categories")


class Migration(migrations.Migration):
    dependencies = [
        ("categories", "0001_initial"),
    ]

    operations = [migrations.RunPython(populate_categories)]
