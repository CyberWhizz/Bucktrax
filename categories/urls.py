from django.urls import path

from . import views

app_name = "categories"
urlpatterns = [
    path("categories/create/", views.create_category, name="create_category"),
    path("subcategories/create/", views.create_subcategory, name="create_subcategory"),
    path("categories/<int:id>/edit/", views.edit_category, name="edit_category"),
    path(
        "subcategories/<int:id>/edit/", views.edit_subcategory, name="edit_subcategory"
    ),
    path("categories/<int:id>/delete/", views.delete_category, name="delete_category"),
    path(
        "subcategories/<int:id>/delete/",
        views.delete_subcategory,
        name="delete_subcategory",
    ),
    
    path(
        "categories/by_flow/<str:type>/",
        views.get_category_choices,
        name="get_category_choices",
    ),
    path(
        "subcategories/by_category/<int:id>/",
        views.get_subcategory_choices,
        name="get_subcategory_choices",
    ),
]
