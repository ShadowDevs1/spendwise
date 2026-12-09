from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from unittest import mock

from apps.accounts.models import CURRENCY_CHOICES, THEME_CHOICES, Profile

User = get_user_model()


class ProfileCreationTests(TestCase):
    def test_profile_created_with_user_and_has_defaults(self):
        user = User.objects.create_user("ali@example.com", "pw-123456-xyz")
        profile = user.profile
        self.assertEqual(Profile.objects.filter(user=user).count(), 1)
        self.assertEqual(profile.currency, "PKR")
        self.assertEqual(profile.theme, "light")
        self.assertEqual(profile.alert_threshold, 80)

    def test_profile_created_for_plain_save_and_superuser(self):
        plain = User(email="plain@example.com")
        plain.set_unusable_password()
        plain.save()
        admin = User.objects.create_superuser("boss@example.com", "pw-123456-xyz")
        self.assertTrue(Profile.objects.filter(user=plain).exists())
        self.assertTrue(Profile.objects.filter(user=admin).exists())

    def test_saving_existing_user_does_not_create_second_profile(self):
        user = User.objects.create_user("ali@example.com", "pw-123456-xyz")
        user.first_name = "Ali"
        user.save()
        self.assertEqual(Profile.objects.filter(user=user).count(), 1)

    def test_user_and_profile_are_atomic(self):
        # If the Profile cannot be created, the user must be rolled back as well.
        with mock.patch.object(Profile.objects, "get_or_create", side_effect=RuntimeError("boom")):
            with self.assertRaises(RuntimeError):
                User.objects.create_user("ali@example.com", "pw-123456-xyz")
        self.assertFalse(User.objects.filter(email="ali@example.com").exists())
        self.assertEqual(Profile.objects.count(), 0)

    def test_one_profile_per_user(self):
        user = User.objects.create_user("ali@example.com", "pw-123456-xyz")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Profile.objects.create(user=user)


class SupportedCurrencyTests(TestCase):
    def setUp(self):
        self.profile = User.objects.create_user("ali@example.com", "pw-123456-xyz").profile

    def test_choices_match_the_six_approved_currencies(self):
        self.assertEqual([c for c, _ in CURRENCY_CHOICES], ["PKR", "USD", "EUR", "GBP", "AED", "SAR"])
        self.assertEqual([c for c, _ in CURRENCY_CHOICES], settings.SUPPORTED_CURRENCIES)

    def test_each_supported_currency_is_valid(self):
        for code in settings.SUPPORTED_CURRENCIES:
            with self.subTest(code=code):
                self.profile.currency = code
                self.profile.full_clean()

    def test_unsupported_currencies_rejected(self):
        for code in ("JPY", "pkr", "", "RUPEE"):
            with self.subTest(code=code):
                self.profile.currency = code
                with self.assertRaises(ValidationError) as ctx:
                    self.profile.full_clean()
                self.assertIn("currency", ctx.exception.message_dict)


class ThemeAndThresholdTests(TestCase):
    def setUp(self):
        self.profile = User.objects.create_user("ali@example.com", "pw-123456-xyz").profile

    def test_valid_themes(self):
        self.assertEqual([t for t, _ in THEME_CHOICES], ["light", "dark", "system"])
        for theme in ("light", "dark", "system"):
            with self.subTest(theme=theme):
                self.profile.theme = theme
                self.profile.full_clean()

    def test_invalid_theme_rejected(self):
        for theme in ("blue", "Dark", ""):
            with self.subTest(theme=theme):
                self.profile.theme = theme
                with self.assertRaises(ValidationError):
                    self.profile.full_clean()

    def test_alert_threshold_range_in_validation_and_database(self):
        for ok in (1, 80, 100):
            self.profile.alert_threshold = ok
            self.profile.full_clean()
        for bad in (0, 101):
            self.profile.alert_threshold = bad
            with self.assertRaises(ValidationError):
                self.profile.full_clean()
            with self.assertRaises(IntegrityError), transaction.atomic():
                Profile.objects.filter(pk=self.profile.pk).update(alert_threshold=bad)  # DB CHECK


class CurrencyLockRuleTests(TestCase):
    """D27. No financial models exist yet, so the 'locked' case is simulated."""

    def setUp(self):
        self.profile = User.objects.create_user("ali@example.com", "pw-123456-xyz").profile

    def test_change_allowed_when_no_financial_records(self):
        self.assertTrue(self.profile.can_change_currency())
        self.profile.currency = "USD"
        self.profile.full_clean()

    def test_change_rejected_when_locked(self):
        with mock.patch.object(Profile, "_has_financial_records", return_value=True):
            self.profile.currency = "USD"
            with self.assertRaises(ValidationError) as ctx:
                self.profile.full_clean()
            self.assertIn("currency", ctx.exception.message_dict)

    def test_unchanged_currency_is_fine_even_when_locked(self):
        with mock.patch.object(Profile, "_has_financial_records", return_value=True):
            self.profile.theme = "dark"
            self.profile.full_clean()


class OwnershipAndIsolationTests(TestCase):
    def setUp(self):
        self.ali = User.objects.create_user("ali@example.com", "pw-123456-xyz")
        self.sara = User.objects.create_user("sara@example.com", "pw-123456-xyz")

    def test_each_user_has_their_own_profile(self):
        self.assertNotEqual(self.ali.profile.pk, self.sara.profile.pk)
        self.assertEqual(self.ali.profile.user, self.ali)
        self.assertEqual(self.sara.profile.user, self.sara)

    def test_changing_one_profile_does_not_touch_the_other(self):
        self.ali.profile.currency = "USD"
        self.ali.profile.theme = "dark"
        self.ali.profile.alert_threshold = 50
        self.ali.profile.save()
        sara = Profile.objects.get(user=self.sara)
        self.assertEqual((sara.currency, sara.theme, sara.alert_threshold), ("PKR", "light", 80))

    def test_queries_scoped_to_a_user_exclude_others(self):
        self.assertEqual(list(Profile.objects.filter(user=self.ali)), [self.ali.profile])
        self.assertNotIn(self.sara.profile, Profile.objects.filter(user=self.ali))

    def test_deleting_a_user_deletes_only_their_profile(self):
        sara_profile_pk = self.sara.profile.pk
        self.ali.delete()
        self.assertEqual(Profile.objects.count(), 1)
        self.assertTrue(Profile.objects.filter(pk=sara_profile_pk).exists())


class CurrencyLockWithRealRecordsTests(TestCase):
    """D27 with the real financial models (Phases 7-8 are now installed)."""

    def setUp(self):
        import datetime
        from decimal import Decimal

        from apps.budgets.models import Budget
        from apps.goals.models import GoalContribution, SavingsGoal
        from apps.transactions.models import Category, Transaction

        self.mods = (Budget, GoalContribution, SavingsGoal, Category, Transaction)
        self.user = User.objects.create_user("ali@example.com", "pw-123456-xyz")
        self.d = datetime.date(2026, 12, 1)
        self.Decimal = Decimal

    def test_categories_alone_do_not_lock(self):
        self.assertTrue(self.user.profile.can_change_currency())

    def test_transaction_locks_and_deleting_it_unlocks(self):
        Budget, GoalContribution, SavingsGoal, Category, Transaction = self.mods
        txn = Transaction.objects.create(user=self.user, kind="expense", amount=self.Decimal("5"), date=self.d,
                                         category=Category.objects.get(user=self.user, name="Food"))
        self.assertFalse(self.user.profile.can_change_currency())
        txn.delete()
        self.assertTrue(self.user.profile.can_change_currency())

    def test_budget_goal_and_contribution_lock(self):
        Budget, GoalContribution, SavingsGoal, Category, Transaction = self.mods
        Budget.objects.create(user=self.user, month=self.d, amount=self.Decimal("10"))
        self.assertFalse(self.user.profile.can_change_currency())
        Budget.objects.all().delete()
        goal = SavingsGoal.objects.create(user=self.user, name="G", target_amount=self.Decimal("10"))
        self.assertFalse(self.user.profile.can_change_currency())
        GoalContribution.objects.create(goal=goal, amount=self.Decimal("1"), date=self.d)
        self.assertFalse(self.user.profile.can_change_currency())
        goal.delete()
        self.assertTrue(self.user.profile.can_change_currency())
