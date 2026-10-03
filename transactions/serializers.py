from django.db.models import Q, OuterRef, Exists
from rest_framework import serializers
from rest_framework.exceptions import NotFound

from .models import Category, Subcategory, UserHiddenCategory, Transaction


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "type"]
        read_only_fields = ["id"]

    def validate_name(self, name):
        return name.lower()

    def validate(self, data):
        name = data.get("name")
        type = self.instance.type if self.instance else data.get("type", "expense")
        user = self.context.get("user")
        if not user:
            raise serializers.ValidationError({"error": "User context missing"})

        hidden_category_subquery = UserHiddenCategory.objects.filter(
            user=user, category=OuterRef("id"))
        qs = Category.objects.filter(
            Q(user=user) | Q(user__isnull=True), name=name, type=type
        ).filter(~Exists(hidden_category_subquery))

        if self.instance:
            qs = qs.exclude(id=self.instance.id)

        if qs.exists():
            raise serializers.ValidationError({
                "name": f"The category name already exists in the {type} section"})
        
        return data

class SubcategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Subcategory
        fields = ["id", "name", "category"]
        read_only_fields = ["id"]

    def validate_name(self, value):
        return value.lower()

    def validate_category(self, value):
        user = self.context.get("user")
        if not value.is_default and user != value.user:
            raise serializers.ValidationError("The category does not exist")
        return value

    def validate(self, data):
        name = data.get("name")
        category = self.instance.category if self.instance else data.get("category")
        user = self.context.get("user")
        if not user:
            raise serializers.ValidationError({"error": "User context missing"})

        hidden_subcategory_subquery = UserHiddenCategory.objects.filter(
            user=user, subcategory=OuterRef("id"))
        qs = Subcategory.objects.filter(
            Q(user=user) | Q(user__isnull=True), name=name, category=category
        ).filter(~Exists(hidden_subcategory_subquery))
        
        if self.instance:
            qs = qs.exclude(id=self.instance.id)
  
        if qs.exists():
            raise serializers.ValidationError({
                "name": f"The subcategory name already exists in this category"})

        return data


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = [
            "id", "date", "flow", "category", "category_name", 
            "subcategory", "subcategory_name", 
            "currency", "amount_original", "note"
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

    def calculate_base_amount(self, currency, amount):
        if currency == "USD":
            return amount

        # TODO connect api for calculating base for different currs
        
    def create(self, validated_data):
        currency = validated_data["currency"]
        amount = validated_data["amount_original"]
        validated_data["amount_base"] = self.calculate_base_amount(currency, amount)
        return self.Meta.model.objects.create(**validated_data)

