from django.core import mail
from django.test import RequestFactory, TestCase
from django.urls import reverse

from .forms import RegistrationForm, LoginForm
from .models import User
from .views import _send_confirmation_email


class UserRegistraionFormTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.data = {
            "email": "example@test.com",
            "password": "test_test",
            "confirm_password": "test_test",
        }
        form = RegistrationForm(cls.data)
        if form.is_valid():
            form.save()
        else:
            raise AssertionError("Error in setUp()")

    def setUp(self):
        self.email = "test@email.com"
        self.password = "test_000"

    def test_user_already_exists(self):
        form = RegistrationForm(self.data)
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_registration_form_is_valid(self):
        form = RegistrationForm(
            {
                "email": self.email,
                "password": self.password,
                "confirm_password": self.password,
            }
        )
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["email"], self.email)

    def test_registration_user_password_mismatch(self):
        invalid_form = RegistrationForm(
            {
                "email": self.email,
                "password": self.password,
                "confirm_password": self.password + "1",
            }
        )
        invalid_form.is_valid()
        self.assertIn("Passwords don't match", invalid_form.non_field_errors())

    def test_registration_user_no_email(self):
        incomplete_form = RegistrationForm(
            {"password": self.password, "confirm_password": self.password}
        )
        incomplete_form.is_valid()
        self.assertTrue(incomplete_form.errors["email"])

    def test_registration_user_no_password(self):
        incomplete_form = RegistrationForm(
            {"email": self.email, "confirm_password": self.password}
        )
        incomplete_form.is_valid()
        self.assertTrue(incomplete_form.errors["password"])

    def test_registration_user_no_confirm_password(self):
        incomplete_form = RegistrationForm(
            {"email": self.email, "password": self.password}
        )
        incomplete_form.is_valid()
        self.assertTrue(incomplete_form.errors["confirm_password"])

    def test_user_password_validation(self):
        invalid_form = RegistrationForm(
            {"email": self.email, "password": "1234567", "confirm_password": "1234567"}
        )
        invalid_form.is_valid()
        self.assertTrue(invalid_form.errors["password"])

    def test_user_default_permissions(self):
        user = User.objects.get(email=self.data["email"])
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_login_user_no_email(self):
        incomplete_form = LoginForm(data={"password": self.data["password"]})
        incomplete_form.is_valid()
        self.assertTrue(incomplete_form.errors["email"])

    def test_login_user_no_password(self):
        incomplete_form = LoginForm(data={"email": self.data["email"]})
        incomplete_form.is_valid()
        self.assertTrue(incomplete_form.errors["password"])

    def test_login_incorrect_credentials(self):
        form = LoginForm(data={"email": self.data["email"], "password": "test?"})
        self.assertIn("Incorrect email or password", form.errors["password"])


class AccountsViewsTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.existing_email = "example@test.com"
        cls.existing_password = "test_test"
        cls.user = User.objects.create_user(
            email=cls.existing_email, password=cls.existing_password
        )

    def setUp(self):
        self.new_email = "test@email.com"
        self.new_password = "test_000"

    def test_register_url_exists(self):
        response = self.client.get(reverse("accounts:register"))
        self.assertEqual(response.status_code, 200)

    def test_register_correct_template_used(self):
        response = self.client.get(reverse("accounts:register"))
        self.assertTemplateUsed(response, "accounts/register.html")

    def test_login_url_exists(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)

    def test_login_correct_template_used(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertTemplateUsed(response, "accounts/login.html")

    def test_user_redirected_after_registration(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "email": self.new_email,
                "password": self.new_password,
                "confirm_password": self.new_password,
            },
        )
        self.assertEqual(response.status_code, 302)

    def test_user_duplicate_registration(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "email": self.existing_email,
                "password": self.existing_password,
                "confirm_password": self.existing_password,
            },
        )
        self.assertEqual(response.status_code, 200)

    def test_user_redirected_after_login(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"email": self.existing_email, "password": self.existing_password},
        )
        self.assertEqual(response.status_code, 302)

    def test_user_deletes_account(self):
        self.client.login(email=self.existing_email, password=self.existing_password)
        self.client.post(reverse("accounts:delete"))
        self.assertFalse(User.objects.filter(email=self.existing_email))

    def test_email_sent(self):
        self.factory = RequestFactory()
        request = self.factory.get(reverse("accounts:register"))
        _send_confirmation_email(request, self.user)
        self.assertEqual(len(mail.outbox), 1)
