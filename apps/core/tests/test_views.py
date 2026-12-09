import datetime
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.core.testing import cat, frozen_today, make_txn, make_user
from apps.goals.models import GoalContribution, SavingsGoal

D = datetime.date


class DashboardEmptyTests(TestCase):
    def setUp(self):
        self.client.force_login(make_user())

    def get(self):
        with frozen_today():
            return self.client.get(reverse("core:home"))

    def test_layout_and_navy_hero(self):
        response = self.get()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "SpendWise")
        self.assertContains(response, "data-theme-toggle")
        self.assertContains(response, "IBM+Plex+Sans")
        self.assertContains(response, 'class="sw-hero')

    def test_empty_states_and_zero_figures_with_no_fabricated_data(self):
        response = self.get()
        self.assertContains(response, "You have no transactions yet")
        self.assertContains(response, "No income or expenses in the last 6 months")
        self.assertContains(response, "No expenses recorded in December 2026")
        self.assertContains(response, "Nothing to show yet")
        self.assertEqual(response.context["totals"]["net"], Decimal("0.00"))
        self.assertEqual(response.context["all_time"]["net"], Decimal("0.00"))

    def test_navigation_links_are_real(self):
        response = self.get()
        for name in ("transactions:list", "transactions:category_list", "budgets:list", "goals:list", "reports:summary"):
            self.assertContains(response, f'href="{reverse(name)}"')


class DashboardDataTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.force_login(self.user)
        make_txn(self.user, "income", "10000.00", D(2026, 11, 20), cat(self.user, "Allowance", "income"))
        make_txn(self.user, "income", "5000.00", D(2026, 12, 1), cat(self.user, "Freelance", "income"))
        make_txn(self.user, "expense", "1200.50", D(2026, 12, 2), cat(self.user, "Food"), "Lunch run")
        make_txn(self.user, "expense", "300.00", D(2026, 12, 5), cat(self.user, "Transport"))
        make_txn(self.user, "expense", "777.00", D(2026, 12, 28), cat(self.user, "Rent"), "Future rent")  # upcoming

    def get(self, **params):
        with frozen_today():
            return self.client.get(reverse("core:home"), params)

    def test_monthly_figures_come_from_the_database(self):
        ctx = self.get().context
        self.assertEqual(ctx["totals"]["income"], Decimal("5000.00"))
        self.assertEqual(ctx["totals"]["expense"], Decimal("1500.50"))
        self.assertEqual(ctx["totals"]["net"], Decimal("3499.50"))

    def test_all_time_net_is_separate_and_excludes_upcoming(self):
        ctx = self.get().context
        self.assertEqual(ctx["all_time"]["net"], Decimal("13499.50"))

    def test_hero_card_shows_monthly_net_formatted(self):
        response = self.get()
        self.assertContains(response, "Rs 3,499.50")
        self.assertContains(response, "Rs 13,499.50")

    def test_previous_month_selector(self):
        ctx = self.get(month="2026-11").context
        self.assertEqual(ctx["totals"]["net"], Decimal("10000.00"))
        self.assertEqual(ctx["month"], D(2026, 11, 1))

    def test_bad_month_falls_back_to_current(self):
        self.assertEqual(self.get(month="garbage").context["month"], D(2026, 12, 1))

    def test_recent_transactions_and_upcoming_note(self):
        response = self.get()
        self.assertContains(response, "Lunch run")
        self.assertContains(response, "Upcoming")
        self.assertContains(response, "1 upcoming transaction")

    def test_category_chart_data(self):
        cats = self.get().context["categories"]
        self.assertEqual([c["name"] for c in cats], ["Food", "Transport"])
        self.assertEqual(cats[0]["share"], 80)

    def test_income_expense_chart_series(self):
        series = self.get().context["series"]
        self.assertEqual(len(series), 6)
        self.assertEqual(series[-1]["income"], Decimal("5000.00"))
        self.assertEqual(series[-2]["income"], Decimal("10000.00"))

    def test_goal_savings_shown_separately_and_not_deducted(self):
        goal = SavingsGoal.objects.create(user=self.user, name="Trip", target_amount=Decimal("5000"))
        GoalContribution.objects.create(goal=goal, amount=Decimal("1000.00"), date=D(2026, 12, 3))
        ctx = self.get().context
        self.assertEqual(ctx["saved"], Decimal("1000.00"))
        self.assertEqual(ctx["totals"]["net"], Decimal("3499.50"))

    def test_another_users_data_never_leaks(self):
        other = make_user("other@example.com")
        make_txn(other, "income", "123456.00", D(2026, 12, 1))
        self.assertNotContains(self.get(), "123,456")
