from django.contrib import admin
from .models import Category, Subcategory, UserHiddenCategory


class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "type", "user"]
    ordering = ["user", "type"]


class SubcategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "user"]
    ordering = ["user", "category"]


class HiddenCategory(admin.ModelAdmin):
    list_display = ["user", "category", "subcategory"]
    ordering = ["user"]


admin.site.register(Category, CategoryAdmin)
admin.site.register(Subcategory, SubcategoryAdmin)
admin.site.register(UserHiddenCategory)
