from django.urls import path

from . import views

app_name = "transactions"
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("transactions/", views.transactions, name="transactions"),
    path("category/create/", views.create_category, name="create_category"),
    path("subcategory/create/", views.create_subcategory, name="create_subcategory"),
    path("category/<int:id>/delete/", views.delete_category, name="delete_category"),
    path("subcategory/<int:id>/delete/", views.delete_subcategory, name="delete_subcategory"),
    path("category/<int:id>/edit/", views.edit_category, name="edit_category"),
    path("subcategory/<int:id>/edit/", views.edit_subcategory, name="edit_subcategory"),
]
