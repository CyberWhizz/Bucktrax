from django.db.models import Q, OuterRef, Exists
from rest_framework import serializers

from .models import Category, Subcategory, UserHiddenCategory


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
            user=user, category=OuterRef("id")
        )
        qs = Category.objects.filter(
            Q(user=user) | Q(user__isnull=True), name=name, type=type
        # only defaults can be hidden so if it exist then remove it 
        # from results to allow saving a new category with the same name
        ).filter(~Exists(hidden_category_subquery))

        if self.instance:
            qs = qs.exclude(id=self.instance.id)

        if qs.exists():
            raise serializers.ValidationError(
                {"name": f"The category name already exists in the {type} section"}
            )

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
            user=user, subcategory=OuterRef("id")
        )
        qs = Subcategory.objects.filter(
            Q(user=user) | Q(user__isnull=True), name=name, category=category
        ).filter(~Exists(hidden_subcategory_subquery))

        if self.instance:
            qs = qs.exclude(id=self.instance.id)

        if qs.exists():
            raise serializers.ValidationError(
                {"name": f"The subcategory name already exists in this category"}
            )

        return data
