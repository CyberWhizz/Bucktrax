from django.test import SimpleTestCase
from django.urls import reverse


class PagesViewsTest(SimpleTestCase):
    def test_home_url_exists(self):
        response = self.client.get(reverse("pages:home"))
        self.assertEqual(response.status_code, 200)

    def test_home_uses_correct_template(self):
        response = self.client.get(reverse("pages:home"))
        self.assertTemplateUsed(response, "pages/home.html")
