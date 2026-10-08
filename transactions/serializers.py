from rest_framework import serializers
from rest_framework.exceptions import NotFound

from .models import Subcategory, Transaction


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = [
            "id",
            "date",
            "flow",
            "category",
            "category_name",
            "subcategory",
            "subcategory_name",
            "currency",
            "amount_original",
            "note",
        ]
        read_only_fields = ["id", "category_name", "subcategory_name"]
        extra_kwargs = {"category": {"required": True, "allow_null": False}}

    def validate_category(self, value):
        user = self.context.get("user")
        if not value.is_default and value.user != user:
            raise NotFound()
        return value

    def validate_subcategory(self, value):
        if not value:
            return

        user = self.context.get("user")
        if not value.is_default and value.user != user:
            raise NotFound()

        return value

    def validate(self, data):
        subcategory = data.get("subcategory")
        if not subcategory:
            return data

        category = data.get("category")
        if not category.subcategories.filter(id=subcategory.id).exists():
            raise serializers.ValidationError(
                "The subcategory does not exist in this category"
            )

        return data

    def calculate_base_amount(self, currency, amount):
        if currency == "USD":
            return amount

        # TODO connect api for calculating base for different currs

    def create(self, validated_data):
        currency = validated_data["currency"]
        amount = validated_data["amount_original"]
        validated_data["amount_base"] = self.calculate_base_amount(currency, amount)
        return self.Meta.model.objects.create(**validated_data)
