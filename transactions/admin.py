from django.contrib import admin

from .models import Category, Subcategory, UserHiddenCategory


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "name", "type", "is_default"]


@admin.register(Subcategory)
class SubcategoryAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "category", "name", "is_default"]


@admin.register(UserHiddenCategory)
class AdminHiddenCategory(admin.ModelAdmin):
    list_display = ["id", "user", "category", "subcategory"]
