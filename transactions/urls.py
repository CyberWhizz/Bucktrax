from django.urls import path

from . import views

app_name = "transactions"
urlpatterns = [
    path("", views.transactions, name="transactions"),
    path("<int:id>/", views.get_transaction_data, name="get_transaction_data"),
    path("create/", views.create_transaction, name="create"),
    path("<int:id>/edit/", views.edit_transaction, name="edit"),
    path("<int:id>/delete/", views.delete_transaction, name="delete"),
    path("history/", views.history, name="history"),
    path("export/", views.export_transactions, name="export_transactions"),
]
