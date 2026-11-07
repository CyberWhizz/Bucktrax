from django.urls import path

from . import views

app_name = "accounts"
urlpatterns = [
    path("register/", views.register, name="register"),
    path("login/", views.login, name="login"),
    path("logout/", views.logout, name="logout"),

    # settings 
    path("settings/", views.settings, name="settings"),
    path("settings/change_nickname/", views.change_nickname, name="change_nickname"),
    path("settings/change_password/", views.change_password, name="change_password"),
    path("settings/change_currency/", views.change_currency, name="change_currency"),
    path("delete/", views.delete, name="delete"),

    # email verification and password reset
    path("confirm/<uidb64>/<token>/", views.confirm_email, name="confirm_email"),
    path("password/forgot/", views.reset_password, name="reset_password"),
    path("password/reset/sent/", views.reset_password_sent, name="reset_password_sent"),
    path(
        "password/reset/<uidb64>/<token>/",
        views.reset_password_confirm,
        name="reset_password_confirm",
    ),
]
