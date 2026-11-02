from django.urls import path

from . import views

app_name = "transactions"
urlpatterns = [
    path("", views.transactions, name="dashboard"),
    path("transactions/", views.transactions, name="transactions"),
    path("history/", views.history, name="history"),
    path("transactions/export/", views.export_transactions, name="export_transactions"),
    path("analytics/", views.show_analytics, name="show_analytics"),
    path(
        "populate_transactions/", 
        views.populate_transactions, 
        name="populate_transactions"
    ),

    # DRF
    path("transactions/create/", views.create_transaction, name="create"),
    path("transactions/<int:id>/edit/", views.edit_transaction, name="edit"),
    path("transactions/<int:id>/delete/", views.delete_transaction, name="delete"),
    path(
        "transactions/<int:id>/",
        views.get_transaction_data,
        name="get_transaction_data",
    ),
]
