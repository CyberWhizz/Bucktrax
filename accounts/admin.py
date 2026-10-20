from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


class CustomUserAdmin(UserAdmin):
    list_filter = ("is_staff", "is_superuser")
    fieldsets = (
        ("Required", {"fields": ("email", "password", "is_email_confirmed")}),
        (("Personal info"), {"fields": ("display_name",)}),
        (
            ("Permissions"),
            {
                "fields": (
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (("Important dates"), {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (("Required", {"fields": ("email", "display_name")}),)
    list_display = ["email", "display_name", "is_staff", "last_login", "date_joined"]
    ordering = ("email",)


admin.site.register(User, CustomUserAdmin)
