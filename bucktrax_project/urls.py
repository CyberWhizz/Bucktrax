from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("accounts.urls")),
    path("", include("pages.urls")),
    path("dashboard/", include("categories.urls")),
    path("dashboard/transactions/", include("transactions.urls")),
]
