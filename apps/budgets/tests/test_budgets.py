import datetime
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from apps.budgets import services
from apps.budgets.models import Budget
from apps.core.testing import cat, frozen_today, make_txn, make_user

D = datetime.date
DEC = Decimal("1")


class StatusRuleTests(SimpleTestCase):
    def test_thresholds_with_80_percent(self):
        s = services.budget_status
        self.assertEqual(s(Decimal("0"), Decimal("100"), 80), services.WITHIN)
        self.assertEqual(s(Decimal("79.99"), Decimal("100"), 80), services.WITHIN)
        self.assertEqual(s(Decimal("80.00"), Decimal("100"), 80), services.WARNING)
        self.assertEqual(s(Decimal("99.99"), Decimal("100"), 80), services.WARNING)
        self.assertEqual(s(Decimal("100.00"), Decimal("100"), 80), services.LIMIT)
        self.assertEqual(s(Decimal("100.01"), Decimal("100"), 80), services.OVER)

    def test_threshold_100_has_no_separate_warning(self):
        s = services.budget_status
        self.assertEqual(s(Decimal("99.99"), Decimal("100"), 100), services.WITHIN)
        self.assertEqual(s(Decimal("100"), Decimal("100"), 100), services.LIMIT)


class BudgetModelTests(TestCase):
    def setUp(self):
        self.user = make_user()

    def test_month_is_normalised_to_first_day(self):
        b = Budget.objects.create(user=self.user, month=D(2026, 12, 17), amount=Decimal("100"))
        self.assertEqual(b.month, D(2026, 12, 1))

    def test_database_refuses_non_first_day_and_zero(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Budget.objects.bulk_create([Budget(user=self.user, month=D(2026, 12, 2), amount=Decimal("10"))])
        with self.assertRaises(IntegrityError), transaction.atomic():
            Budget.objects.create(user=self.user, month=D(2026, 12, 1), amount=Decimal("0"))

    def test_one_overall_and_one_category_budget_per_month(self):
        Budget.objects.create(user=self.user, month=D(2026, 12, 1), amount=Decimal("100"))
        with self.assertRaises(IntegrityError), transaction.atomic():
            Budget.objects.create(user=self.user, month=D(2026, 12, 1), amount=Decimal("200"))
        food = cat(self.user, "Food")
        Budget.objects.create(user=self.user, month=D(2026, 12, 1), category=food, amount=Decimal("50"))
        with self.assertRaises(IntegrityError), transaction.atomic():
            Budget.objects.create(user=self.user, month=D(2026, 12, 1), category=food, amount=Decimal("60"))

    def test_budget_category_must_be_own_expense_category(self):
        other = make_user("other@example.com")
        with frozen_today():
            for category in (cat(self.user, "Salary", "income"), cat(other, "Food")):
                with self.subTest(category=category), self.assertRaises(ValidationError):
                    Budget(user=self.user, month=D(2026, 12, 1), category=category, amount=Decimal("10")).full_clean()


class BudgetProgressTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.food = cat(self.user, "Food")

    def rows(self):
        with frozen_today():
            return {r["name"]: r for r in services.month_budgets(self.user, D(2026, 12, 1))}

    def test_category_budget_counts_only_that_category(self):
        Budget.objects.create(user=self.user, month=D(2026, 12, 1), category=self.food, amount=Decimal("1000"))
        make_txn(self.user, "expense", "850.00", D(2026, 12, 3), self.food)
        make_txn(self.user, "expense", "500.00", D(2026, 12, 4), cat(self.user, "Books"))
        row = self.rows()["Food"]
        self.assertEqual(row["spent"], Decimal("850.00"))
        self.assertEqual(row["percent"], 85)
        self.assertEqual(row["status"], services.WARNING)

    def test_overall_budget_counts_all_expenses_but_not_income(self):
        Budget.objects.create(user=self.user, month=D(2026, 12, 1), amount=Decimal("1000"))
        make_txn(self.user, "expense", "850.00", D(2026, 12, 3), self.food)
        make_txn(self.user, "expense", "500.00", D(2026, 12, 4), cat(self.user, "Books"))
        make_txn(self.user, "income", "9000.00", D(2026, 12, 4))
        row = self.rows()["Overall monthly budget"]
        self.assertEqual(row["spent"], Decimal("1350.00"))
        self.assertEqual(row["status"], services.OVER)
        self.assertEqual(row["percent"], 135)
        self.assertEqual(row["bar"], 100)
        self.assertEqual(row["over_by"], Decimal("350.00"))

    def test_limit_reached_exactly(self):
        Budget.objects.create(user=self.user, month=D(2026, 12, 1), category=self.food, amount=Decimal("100.00"))
        make_txn(self.user, "expense", "100.00", D(2026, 12, 3), self.food)
        self.assertEqual(self.rows()["Food"]["status"], services.LIMIT)

    def test_upcoming_expense_not_counted_and_other_month_ignored(self):
        Budget.objects.create(user=self.user, month=D(2026, 12, 1), category=self.food, amount=Decimal("100.00"))
        make_txn(self.user, "expense", "90.00", D(2026, 12, 28), self.food)  # upcoming
        make_txn(self.user, "expense", "90.00", D(2026, 11, 28), self.food)  # previous month
        row = self.rows()["Food"]
        self.assertEqual(row["spent"], Decimal("0.00"))
        self.assertEqual(row["status"], services.WITHIN)

    def test_percent_rounds_down(self):
        Budget.objects.create(user=self.user, month=D(2026, 12, 1), category=self.food, amount=Decimal("100.00"))
        make_txn(self.user, "expense", "99.99", D(2026, 12, 3), self.food)
        self.assertEqual(self.rows()["Food"]["percent"], 99)

    def test_alert_threshold_comes_from_profile(self):
        self.user.profile.alert_threshold = 50
        self.user.profile.save()
        Budget.objects.create(user=self.user, month=D(2026, 12, 1), category=self.food, amount=Decimal("100.00"))
        make_txn(self.user, "expense", "50.00", D(2026, 12, 3), self.food)
        self.assertEqual(self.rows()["Food"]["status"], services.WARNING)


class BudgetViewTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.force_login(self.user)
        self.food = cat(self.user, "Food")

    def test_requires_sign_in(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("budgets:list")).status_code, 302)

    def test_empty_state(self):
        with frozen_today():
            self.assertContains(self.client.get(reverse("budgets:list")), "No budgets for")

    def test_create_category_and_overall_budget(self):
        with frozen_today():
            self.client.post(reverse("budgets:create"), {"month": "2026-12", "category": self.food.pk, "amount": "5000.00"})
            self.client.post(reverse("budgets:create"), {"month": "2026-12", "category": "", "amount": "20000.00"})
        self.assertEqual(Budget.objects.filter(user=self.user).count(), 2)
        self.assertTrue(Budget.objects.filter(user=self.user, category__isnull=True, amount=Decimal("20000.00")).exists())

    def test_duplicate_budget_rejected_with_message(self):
        Budget.objects.create(user=self.user, month=D(2026, 12, 1), category=self.food, amount=Decimal("100"))
        with frozen_today():
            response = self.client.post(reverse("budgets:create"), {"month": "2026-12", "category": self.food.pk, "amount": "50"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already exists")
        self.assertEqual(Budget.objects.count(), 1)

    def test_income_category_not_offered_or_accepted(self):
        with frozen_today():
            response = self.client.post(reverse("budgets:create"), {
                "month": "2026-12", "category": cat(self.user, "Salary", "income").pk, "amount": "100"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Budget.objects.count(), 0)

    def test_edit_changes_amount_only(self):
        b = Budget.objects.create(user=self.user, month=D(2026, 12, 1), category=self.food, amount=Decimal("100"))
        with frozen_today():
            response = self.client.post(reverse("budgets:edit", args=[b.pk]),
                                        {"month": "2027-01", "category": "", "amount": "250.00"})
        self.assertEqual(response.status_code, 302)
        b.refresh_from_db()
        self.assertEqual((b.amount, b.month, b.category_id), (Decimal("250.00"), D(2026, 12, 1), self.food.pk))

    def test_delete_budget(self):
        b = Budget.objects.create(user=self.user, month=D(2026, 12, 1), amount=Decimal("100"))
        self.client.post(reverse("budgets:delete", args=[b.pk]))
        self.assertFalse(Budget.objects.exists())

    def test_ownership(self):
        other = make_user("other@example.com")
        b = Budget.objects.create(user=other, month=D(2026, 12, 1), amount=Decimal("100"))
        for name in ("budgets:edit", "budgets:delete"):
            self.assertEqual(self.client.get(reverse(name, args=[b.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("budgets:delete", args=[b.pk])).status_code, 404)
        self.assertTrue(Budget.objects.filter(pk=b.pk).exists())

    def test_list_shows_status_words(self):
        Budget.objects.create(user=self.user, month=D(2026, 12, 1), category=self.food, amount=Decimal("100"))
        make_txn(self.user, "expense", "120.00", D(2026, 12, 3), self.food)
        with frozen_today():
            response = self.client.get(reverse("budgets:list"), {"month": "2026-12"})
        self.assertContains(response, "Over budget")
        self.assertContains(response, "120%")

    def test_deleting_a_category_removes_its_budgets(self):
        gift = cat(self.user, "Health")
        Budget.objects.create(user=self.user, month=D(2026, 12, 1), category=gift, amount=Decimal("100"))
        self.client.post(reverse("transactions:category_delete", args=[gift.pk]))
        self.assertFalse(Budget.objects.exists())
