import datetime
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from apps.core.testing import cat, frozen_today, make_txn, make_user
from apps.transactions import services
from apps.transactions.models import Category, Transaction

D = datetime.date


class DefaultCategoryTests(TestCase):
    def test_new_user_gets_default_categories(self):
        user = make_user()
        self.assertEqual(Category.objects.filter(user=user, kind="expense").count(), 7)
        self.assertEqual(Category.objects.filter(user=user, kind="income").count(), 5)

    def test_other_exists_for_both_kinds(self):
        user = make_user()
        self.assertTrue(Category.objects.filter(user=user, name="Other", kind="income").exists())
        self.assertTrue(Category.objects.filter(user=user, name="Other", kind="expense").exists())

    def test_seeding_twice_creates_nothing_new(self):
        user = make_user()
        self.assertEqual(services.seed_default_categories(user), 0)
        self.assertEqual(Category.objects.filter(user=user).count(), 12)

    def test_each_user_has_their_own_copy(self):
        a, b = make_user("a@example.com"), make_user("b@example.com")
        self.assertEqual(Category.objects.filter(user=a).count(), 12)
        self.assertEqual(Category.objects.filter(user=b).count(), 12)
        self.assertFalse(Category.objects.filter(user=a, pk__in=Category.objects.filter(user=b)).exists())


class CategoryRuleTests(TestCase):
    def setUp(self):
        self.user = make_user()

    def test_name_unique_per_user_and_kind_ignoring_case(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Category.objects.create(user=self.user, name="food", kind="expense")

    def test_same_name_allowed_in_other_kind(self):
        Category.objects.create(user=self.user, name="Refunds", kind="income")
        Category.objects.create(user=self.user, name="Refunds", kind="expense")

    def test_kind_cannot_change(self):
        c = cat(self.user, "Food")
        c.kind = "income"
        with self.assertRaises(ValueError):
            c.save()

    def test_name_is_trimmed_and_spaces_collapsed(self):
        c = Category.objects.create(user=self.user, name="  Pocket   money ", kind="income")
        self.assertEqual(c.name, "Pocket money")


class TransactionRuleTests(TestCase):
    def setUp(self):
        self.user = make_user()

    def build(self, **kw):
        data = dict(user=self.user, kind="expense", amount=Decimal("10.00"), date=D(2026, 12, 10),
                    category=cat(self.user, "Food"))
        data.update(kw)
        return Transaction(**data)

    def test_valid_transaction_passes(self):
        with frozen_today():
            self.build().full_clean()

    def test_category_kind_must_match(self):
        with frozen_today(), self.assertRaises(ValidationError) as ctx:
            self.build(category=cat(self.user, "Salary", "income")).full_clean()
        self.assertIn("category", ctx.exception.message_dict)

    def test_category_must_belong_to_user(self):
        other = make_user("other@example.com")
        with frozen_today(), self.assertRaises(ValidationError):
            self.build(category=cat(other, "Food")).full_clean()

    def test_amount_must_be_positive(self):
        for bad in ("0", "0.00", "-5"):
            with self.subTest(amount=bad), frozen_today(), self.assertRaises(ValidationError):
                self.build(amount=Decimal(bad)).full_clean()

    def test_database_refuses_zero_amount(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Transaction.objects.create(user=self.user, kind="expense", amount=Decimal("0"),
                                       date=D(2026, 12, 1), category=cat(self.user, "Food"))

    def test_date_window(self):
        with frozen_today():
            self.build(date=D(2027, 1, 14)).full_clean()  # today + 30 days
            for bad in (D(2027, 1, 15), D(1999, 12, 31)):
                with self.subTest(date=bad), self.assertRaises(ValidationError):
                    self.build(date=bad).full_clean()

    def test_source_only_for_income_in_database(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Transaction.objects.create(user=self.user, kind="expense", amount=Decimal("5"), source="Boss",
                                       date=D(2026, 12, 1), category=cat(self.user, "Food"))

    def test_category_with_transactions_cannot_be_deleted(self):
        txn = make_txn(self.user, "expense", "5", D(2026, 12, 1), cat(self.user, "Food"))
        with self.assertRaises(Exception):
            with transaction.atomic():
                txn.category.delete()
        self.assertTrue(Category.objects.filter(pk=txn.category_id).exists())

    def test_upcoming_flag(self):
        with frozen_today():
            self.assertTrue(self.build(date=D(2026, 12, 16)).is_upcoming)
            self.assertFalse(self.build(date=D(2026, 12, 15)).is_upcoming)


class CalculationTests(TestCase):
    def setUp(self):
        self.user = make_user()

    def test_decimal_sums_are_exact(self):
        make_txn(self.user, "expense", "0.10", D(2026, 12, 1))
        make_txn(self.user, "expense", "0.20", D(2026, 12, 2))
        with frozen_today():
            t = services.month_totals(self.user, D(2026, 12, 1))
        self.assertEqual(t["expense"], Decimal("0.30"))
        self.assertIsInstance(t["expense"], Decimal)

    def test_monthly_and_all_time_net(self):
        make_txn(self.user, "income", "1000.00", D(2026, 11, 20))
        make_txn(self.user, "income", "500.00", D(2026, 12, 1))
        make_txn(self.user, "expense", "200.50", D(2026, 12, 3))
        with frozen_today():
            month = services.month_totals(self.user, D(2026, 12, 1))
            everything = services.all_time_totals(self.user)
        self.assertEqual(month, {"income": Decimal("500.00"), "expense": Decimal("200.50"), "net": Decimal("299.50")})
        self.assertEqual(everything["net"], Decimal("1299.50"))

    def test_upcoming_transactions_are_not_counted_until_their_date(self):
        make_txn(self.user, "expense", "300.00", D(2026, 12, 20))
        with frozen_today(D(2026, 12, 15)):
            self.assertEqual(services.month_totals(self.user, D(2026, 12, 1))["expense"], Decimal("0.00"))
        with frozen_today(D(2026, 12, 20)):
            self.assertEqual(services.month_totals(self.user, D(2026, 12, 1))["expense"], Decimal("300.00"))

    def test_month_boundaries(self):
        make_txn(self.user, "expense", "1.00", D(2026, 11, 30))
        make_txn(self.user, "expense", "2.00", D(2026, 12, 1))
        with frozen_today():
            self.assertEqual(services.month_totals(self.user, D(2026, 12, 1))["expense"], Decimal("2.00"))
            self.assertEqual(services.month_totals(self.user, D(2026, 11, 1))["expense"], Decimal("1.00"))

    def test_other_users_data_is_never_included(self):
        other = make_user("other@example.com")
        make_txn(other, "income", "999.00", D(2026, 12, 1))
        with frozen_today():
            self.assertEqual(services.all_time_totals(self.user)["income"], Decimal("0.00"))

    def test_category_breakdown_sorted_with_shares(self):
        make_txn(self.user, "expense", "75.00", D(2026, 12, 1), cat(self.user, "Food"))
        make_txn(self.user, "expense", "25.00", D(2026, 12, 2), cat(self.user, "Books"))
        make_txn(self.user, "income", "500.00", D(2026, 12, 2))
        with frozen_today():
            rows = services.expense_by_category(self.user, D(2026, 12, 1))
        self.assertEqual([r["name"] for r in rows], ["Food", "Books"])
        self.assertEqual([r["share"] for r in rows], [75, 25])

    def test_monthly_series_has_six_months_oldest_first(self):
        make_txn(self.user, "income", "100.00", D(2026, 12, 1))
        with frozen_today():
            series = services.monthly_series(self.user, D(2026, 12, 1), 6)
        self.assertEqual(series[0]["month"], D(2026, 7, 1))
        self.assertEqual(series[-1]["month"], D(2026, 12, 1))
        self.assertEqual(series[-1]["income_pct"], 100)
