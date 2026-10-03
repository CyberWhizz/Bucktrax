from django.urls import path

from . import views

app_name = "transactions"
urlpatterns = [
    path("transactions/", views.transactions, name="transactions"),
    path("transactions/export/", views.export_transactions, name="export_transactions"),
    path("history/", views.history, name="history"),
    path("category/create/", views.create_category, name="create_category"),
    path("subcategory/create/", views.create_subcategory, name="create_subcategory"),
    path("category/<int:id>/delete/", views.delete_category, name="delete_category"),
    path("subcategory/<int:id>/delete/", views.delete_subcategory, name="delete_subcategory"),
    path("category/<int:id>/edit/", views.edit_category, name="edit_category"),
    path("subcategory/<int:id>/edit/", views.edit_subcategory, name="edit_subcategory"),
    path("transactions/get_choices/flow/<str:value>/", views.get_category_choices, name="get_category_choices"),
    path("transactions/get_choices/category/<int:value>/", views.get_subcategory_choices, name="get_subcategory_choices"),
    path("transaction/<int:id>/get/", views.get_transaction_data, name="get_transaction_data"),
    path("transaction/create/", views.create_transaction, name="create_transaction"),
    path("transaction/<int:id>/edit/", views.edit_transaction, name="edit_transaction"),
    path("transaction/<int:id>/delete/", views.delete_transaction, name="delete_transaction"),
]
