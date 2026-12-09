import os
from io import StringIO
from unittest import mock

from django.contrib.auth import authenticate, get_user_model
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase

from apps.accounts.models import Profile

User = get_user_model()


class UserModelTests(TestCase):
    def test_custom_user_model_is_configured(self):
        self.assertEqual(User._meta.label, "accounts.User")
        self.assertEqual(User.USERNAME_FIELD, "email")
        self.assertEqual(User.REQUIRED_FIELDS, [])
        self.assertNotIn("username", [f.name for f in User._meta.get_fields()])

    def test_create_user_with_email_and_password(self):
        user = User.objects.create_user("ali@example.com", "S3cure-pass-phrase")
        self.assertEqual(user.email, "ali@example.com")
        self.assertTrue(user.check_password("S3cure-pass-phrase"))
        self.assertNotEqual(user.password, "S3cure-pass-phrase")  # hashed, never plain
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_login_with_email(self):
        User.objects.create_user("ali@example.com", "S3cure-pass-phrase")
        self.assertIsNotNone(authenticate(username="ali@example.com", password="S3cure-pass-phrase"))
        self.assertIsNone(authenticate(username="ali@example.com", password="wrong"))

    def test_email_is_required(self):
        for empty in ("", "   ", None):
            with self.subTest(empty=empty), self.assertRaises(ValueError):
                User.objects.create_user(empty, "pw")

    def test_create_superuser(self):
        admin = User.objects.create_superuser("boss@example.com", "S3cure-pass-phrase")
        self.assertTrue(admin.is_staff and admin.is_superuser)
        with self.assertRaises(ValueError):
            User.objects.create_superuser("x@example.com", "pw", is_staff=False)
        with self.assertRaises(ValueError):
            User.objects.create_superuser("y@example.com", "pw", is_superuser=False)

    def test_createsuperuser_command_noninteractive(self):
        with mock.patch.dict(os.environ, {"DJANGO_SUPERUSER_PASSWORD": "S3cure-pass-phrase"}):
            call_command("createsuperuser", interactive=False, email="Root@Example.com", stdout=StringIO())
        root = User.objects.get(email="root@example.com")
        self.assertTrue(root.is_superuser)
        self.assertTrue(hasattr(root, "profile"))


class EmailNormalizationTests(TestCase):
    def test_manager_lowercases_whole_address_and_trims(self):
        user = User.objects.create_user("  Ali.Khan@Example.COM  ", "pw-123456-xyz")
        self.assertEqual(user.email, "ali.khan@example.com")

    def test_save_lowercases_even_without_manager(self):
        user = User(email="MIXED@Example.com")
        user.set_unusable_password()
        user.save()
        user.refresh_from_db()
        self.assertEqual(user.email, "mixed@example.com")

    def test_changing_email_via_save_is_lowercased(self):
        user = User.objects.create_user("a@example.com", "pw-123456-xyz")
        user.email = "NEW@Example.com"
        user.save()
        user.refresh_from_db()
        self.assertEqual(user.email, "new@example.com")

    def test_login_is_case_insensitive_for_the_stored_address(self):
        User.objects.create_user("Ali@Example.com", "S3cure-pass-phrase")
        self.assertIsNotNone(authenticate(username="ali@example.com", password="S3cure-pass-phrase"))


class DuplicateEmailTests(TestCase):
    def setUp(self):
        User.objects.create_user("ali@example.com", "pw-123456-xyz")

    def test_exact_duplicate_rejected(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user("ali@example.com", "pw-123456-xyz")

    def test_different_case_duplicate_rejected(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user("ALI@EXAMPLE.COM", "pw-123456-xyz")

    def test_failed_duplicate_leaves_no_orphan_profile(self):
        before = Profile.objects.count()
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user("Ali@Example.com", "pw-123456-xyz")
        self.assertEqual(Profile.objects.count(), before)
        self.assertEqual(User.objects.count(), 1)

    def test_database_constraint_catches_case_variants_that_skip_save(self):
        # bulk_create skips User.save(), so only the Lower(email) DB constraint can stop this.
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.bulk_create([User(email="ALI@example.com", password="x")])
