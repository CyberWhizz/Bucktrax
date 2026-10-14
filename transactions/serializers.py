from rest_framework import serializers
from rest_framework.exceptions import NotFound

from .exceptions import CurrencyConversionError
from .models import Subcategory, Transaction
from .services import convert_to_base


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
        try:
            return convert_to_base(currency, amount)
        except CurrencyConversionError as e:
            print(str(e))
            raise serializers.ValidationError("detail", str(e))

    def create(self, validated_data):
        currency = validated_data["currency"]
        amount_original = validated_data["amount_original"]
        amount_base = self.calculate_base_amount(currency, amount_original)
        validated_data["amount_base"] = amount_base

        return self.Meta.model.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.amount_base = self.calculate_base_amount(
            instance.currency, instance.amount_original
        )
        instance.save()
        
        return instance
