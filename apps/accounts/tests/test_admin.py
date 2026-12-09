from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.accounts.admin import UserCreationForm

User = get_user_model()


class AdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser("boss@example.com", "pw-123456-xyz")

    def setUp(self):
        self.client.force_login(self.admin)

    def test_admin_lists_load(self):
        for name in ("accounts_user_changelist", "accounts_profile_changelist", "accounts_user_add"):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(f"admin:{name}")).status_code, 200)

    def test_admin_change_page_shows_profile_inline(self):
        response = self.client.get(reverse("admin:accounts_user_change", args=[self.admin.pk]))
        self.assertContains(response, "Profile")
        self.assertContains(response, 'name="profile-0-currency"')

    def test_admin_creation_form_lowercases_and_blocks_case_duplicate(self):
        User.objects.create_user("ali@example.com", "pw-123456-xyz")
        form = UserCreationForm(data={"email": "ALI@Example.com", "usable_password": "true",
                                      "password1": "S3cure-pass-phrase", "password2": "S3cure-pass-phrase"})
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

        form = UserCreationForm(data={"email": " New@Example.com ", "usable_password": "true",
                                      "password1": "S3cure-pass-phrase", "password2": "S3cure-pass-phrase"})
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(user.email, "new@example.com")
        self.assertTrue(hasattr(user, "profile"))
