import datetime
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.core.testing import cat, frozen_today, make_txn, make_user
from apps.transactions.models import Category, Transaction

D = datetime.date


class AuthAndOwnershipTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.other = make_user("other@example.com")
        self.txn = make_txn(self.other, "expense", "10.00", D(2026, 12, 1), cat(self.other, "Food"))

    def test_pages_require_sign_in(self):
        for name in ("transactions:list", "transactions:create", "transactions:category_list", "core:home"):
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 302)
                self.assertIn("/admin/login/", response["Location"])

    def test_cannot_open_edit_or_delete_another_users_transaction(self):
        self.client.force_login(self.user)
        for name in ("transactions:edit", "transactions:delete"):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name, args=[self.txn.pk])).status_code, 404)
                self.assertEqual(self.client.post(reverse(name, args=[self.txn.pk])).status_code, 404)
        self.assertTrue(Transaction.objects.filter(pk=self.txn.pk).exists())

    def test_cannot_use_another_users_category(self):
        self.client.force_login(self.user)
        with frozen_today():
            response = self.client.post(reverse("transactions:create"), {
                "kind": "expense", "amount": "5.00", "date": "2026-12-10",
                "category": cat(self.other, "Food").pk, "payment_method": "cash",
            })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Transaction.objects.filter(user=self.user).count(), 0)

    def test_list_shows_only_own_transactions(self):
        make_txn(self.user, "expense", "77.00", D(2026, 12, 2), description="mine")
        self.client.force_login(self.user)
        with frozen_today():
            response = self.client.get(reverse("transactions:list"))
        self.assertContains(response, "mine")
        self.assertNotContains(response, "10.00")


class TransactionCrudTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.force_login(self.user)

    def post_new(self, **overrides):
        data = {"kind": "expense", "amount": "250.50", "date": "2026-12-10",
                "category": cat(self.user, "Food").pk, "description": "Lunch", "payment_method": "cash", "source": ""}
        data.update(overrides)
        with frozen_today():
            return self.client.post(reverse("transactions:create"), data)

    def test_add_expense(self):
        response = self.post_new()
        self.assertRedirects(response, reverse("transactions:list"))
        txn = Transaction.objects.get(user=self.user)
        self.assertEqual(txn.amount, Decimal("250.50"))
        self.assertEqual(txn.kind, "expense")
        self.assertEqual(txn.user, self.user)

    def test_add_income_with_source(self):
        self.post_new(kind="income", category=cat(self.user, "Allowance", "income").pk, source="Parents", amount="15000")
        txn = Transaction.objects.get(user=self.user)
        self.assertEqual(txn.kind, "income")
        self.assertEqual(txn.source, "Parents")

    def test_expense_source_is_dropped(self):
        self.post_new(source="should vanish")
        self.assertEqual(Transaction.objects.get().source, "")

    def test_kind_and_category_mismatch_is_rejected(self):
        response = self.post_new(kind="income")  # Food is an expense category
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Transaction.objects.count(), 0)

    def test_invalid_amounts_rejected(self):
        for bad in ("0", "-1", "abc", ""):
            with self.subTest(amount=bad):
                self.assertEqual(self.post_new(amount=bad).status_code, 200)
        self.assertEqual(Transaction.objects.count(), 0)

    def test_date_too_far_in_future_rejected(self):
        self.assertEqual(self.post_new(date="2027-03-01").status_code, 200)
        self.assertEqual(Transaction.objects.count(), 0)

    def test_future_date_within_30_days_saved_as_upcoming(self):
        response = self.post_new(date="2026-12-20")
        self.assertEqual(response.status_code, 302)
        with frozen_today():
            self.assertTrue(Transaction.objects.get().is_upcoming)
            page = self.client.get(reverse("transactions:list"))
        self.assertContains(page, "Upcoming")

    def test_edit_transaction(self):
        self.post_new()
        txn = Transaction.objects.get()
        with frozen_today():
            response = self.client.post(reverse("transactions:edit", args=[txn.pk]), {
                "kind": "expense", "amount": "300.00", "date": "2026-12-11",
                "category": cat(self.user, "Transport").pk, "description": "Taxi", "payment_method": "card", "source": "",
            })
        self.assertRedirects(response, reverse("transactions:list"))
        txn.refresh_from_db()
        self.assertEqual((txn.amount, txn.description, txn.category.name), (Decimal("300.00"), "Taxi", "Transport"))

    def test_delete_transaction_needs_post(self):
        self.post_new()
        txn = Transaction.objects.get()
        self.assertEqual(self.client.get(reverse("transactions:delete", args=[txn.pk])).status_code, 200)
        self.assertTrue(Transaction.objects.exists())
        self.client.post(reverse("transactions:delete", args=[txn.pk]))
        self.assertFalse(Transaction.objects.exists())

    def test_empty_state(self):
        with frozen_today():
            response = self.client.get(reverse("transactions:list"))
        self.assertContains(response, "No transactions yet")


class FilterTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.force_login(self.user)
        make_txn(self.user, "expense", "100.00", D(2026, 12, 1), cat(self.user, "Food"), "Pizza night")
        make_txn(self.user, "expense", "50.00", D(2026, 11, 5), cat(self.user, "Books"), "Textbook")
        make_txn(self.user, "income", "900.00", D(2026, 12, 2), cat(self.user, "Allowance", "income"), "Monthly money", "Parents")
        make_txn(self.user, "expense", "40.00", D(2026, 12, 25), cat(self.user, "Transport"), "Bus pass")  # upcoming

    def get(self, **params):
        with frozen_today():
            return self.client.get(reverse("transactions:list"), params)

    def descriptions(self, response):
        return {t.description for t in response.context["page"].object_list}

    def test_search_matches_description_category_and_source(self):
        self.assertEqual(self.descriptions(self.get(q="pizza")), {"Pizza night"})
        self.assertEqual(self.descriptions(self.get(q="books")), {"Textbook"})
        self.assertEqual(self.descriptions(self.get(q="parents")), {"Monthly money"})

    def test_type_filter(self):
        self.assertEqual(self.descriptions(self.get(kind="income")), {"Monthly money"})

    def test_category_filter(self):
        self.assertEqual(self.descriptions(self.get(category=cat(self.user, "Food").pk)), {"Pizza night"})

    def test_date_range_filter(self):
        got = self.descriptions(self.get(date_from="2026-12-01", date_to="2026-12-02"))
        self.assertEqual(got, {"Pizza night", "Monthly money"})

    def test_upcoming_status_filter_and_totals_exclude_upcoming(self):
        response = self.get(status="upcoming")
        self.assertEqual(self.descriptions(response), {"Bus pass"})
        self.assertEqual(response.context["totals"]["expense"], Decimal("0.00"))

    def test_totals_count_only_dated_today_or_earlier(self):
        response = self.get()
        self.assertEqual(response.context["totals"]["expense"], Decimal("150.00"))
        self.assertEqual(response.context["totals"]["income"], Decimal("900.00"))

    def test_no_match_message(self):
        self.assertContains(self.get(q="zzzz"), "No transactions match")


class CategoryViewTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.force_login(self.user)

    def test_list_shows_defaults(self):
        response = self.client.get(reverse("transactions:category_list"))
        for name in ("Food", "Allowance", "Rent", "Salary"):
            self.assertContains(response, name)

    def test_create_category(self):
        response = self.client.post(reverse("transactions:category_create"),
                                    {"name": "Gym", "kind": "expense", "color": "#0F766E"})
        self.assertRedirects(response, reverse("transactions:category_list"))
        self.assertTrue(Category.objects.filter(user=self.user, name="Gym", kind="expense").exists())

    def test_duplicate_name_rejected_ignoring_case(self):
        response = self.client.post(reverse("transactions:category_create"),
                                    {"name": "food", "kind": "expense", "color": "#0F766E"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Category.objects.filter(user=self.user, name__iexact="food", kind="expense").count(), 1)

    def test_edit_renames_but_kind_cannot_change(self):
        food = cat(self.user, "Food")
        self.client.post(reverse("transactions:category_edit", args=[food.pk]),
                         {"name": "Groceries", "kind": "income", "color": "#B45309"})
        food.refresh_from_db()
        self.assertEqual((food.name, food.kind), ("Groceries", "expense"))

    def test_delete_unused_category(self):
        gift = cat(self.user, "Gift", "income")
        self.client.post(reverse("transactions:category_delete", args=[gift.pk]))
        self.assertFalse(Category.objects.filter(pk=gift.pk).exists())

    def test_delete_category_in_use_is_blocked(self):
        food = cat(self.user, "Food")
        make_txn(self.user, "expense", "5.00", D(2026, 12, 1), food)
        self.client.post(reverse("transactions:category_delete", args=[food.pk]))
        self.assertTrue(Category.objects.filter(pk=food.pk).exists())

    def test_cannot_touch_another_users_category(self):
        other = make_user("other@example.com")
        theirs = cat(other, "Food")
        self.assertEqual(self.client.get(reverse("transactions:category_edit", args=[theirs.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("transactions:category_delete", args=[theirs.pk])).status_code, 404)
