import datetime
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.core.testing import cat, frozen_today, make_txn, make_user
from apps.goals import services
from apps.goals.models import GoalContribution, SavingsGoal
from apps.transactions import services as txn_services
from apps.transactions.models import Transaction

D = datetime.date


def goal(user, name="Laptop", target="1000.00", **kw):
    return SavingsGoal.objects.create(user=user, name=name, target_amount=Decimal(target), **kw)


def contribute(g, amount, date=D(2026, 12, 1)):
    return GoalContribution.objects.create(goal=g, amount=Decimal(amount), date=date)


class GoalProgressTests(TestCase):
    def setUp(self):
        self.user = make_user()

    def test_progress_is_real_sum_of_contributions(self):
        g = goal(self.user)
        contribute(g, "100.10")
        contribute(g, "200.20")
        p = services.goal_progress(g)
        self.assertEqual(p["saved"], Decimal("300.30"))
        self.assertEqual(p["percent"], 30)
        self.assertEqual(p["remaining"], Decimal("699.70"))
        self.assertFalse(p["complete"])

    def test_no_contributions_is_zero(self):
        p = services.goal_progress(goal(self.user))
        self.assertEqual((p["saved"], p["percent"]), (Decimal("0.00"), 0))

    def test_overfunded_goal_caps_percent_and_shows_excess(self):
        g = goal(self.user, target="100.00")
        contribute(g, "130.00")
        p = services.goal_progress(g)
        self.assertEqual((p["percent"], p["excess"], p["complete"]), (100, Decimal("30.00"), True))

    def test_percent_rounds_down(self):
        g = goal(self.user, target="100.00")
        contribute(g, "99.99")
        self.assertEqual(services.goal_progress(g)["percent"], 99)

    def test_contributions_are_separate_from_expenses(self):
        g = goal(self.user)
        contribute(g, "400.00", D(2026, 12, 2))
        make_txn(self.user, "income", "1000.00", D(2026, 12, 1))
        with frozen_today():
            totals = txn_services.month_totals(self.user, D(2026, 12, 1))
            self.assertEqual(totals["expense"], Decimal("0.00"))
            self.assertEqual(totals["net"], Decimal("1000.00"))
        self.assertEqual(Transaction.objects.filter(kind="expense").count(), 0)
        self.assertEqual(services.total_saved(self.user), Decimal("400.00"))

    def test_total_saved_ignores_other_users(self):
        other = make_user("other@example.com")
        contribute(goal(other), "999.00")
        self.assertEqual(services.total_saved(self.user), Decimal("0.00"))


class GoalViewTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.force_login(self.user)

    def test_requires_sign_in(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("goals:list")).status_code, 302)

    def test_empty_state(self):
        self.assertContains(self.client.get(reverse("goals:list")), "No savings goals yet")

    def test_create_goal(self):
        with frozen_today():
            response = self.client.post(reverse("goals:create"), {"name": "  New   phone ", "target_amount": "50000.00", "deadline": "2027-06-01"})
        g = SavingsGoal.objects.get()
        self.assertRedirects(response, reverse("goals:detail", args=[g.pk]))
        self.assertEqual((g.name, g.target_amount, g.user), ("New phone", Decimal("50000.00"), self.user))

    def test_goal_validation(self):
        with frozen_today():
            for data in (
                {"name": "", "target_amount": "10"},
                {"name": "X", "target_amount": "0"},
                {"name": "X", "target_amount": "10", "deadline": "2026-01-01"},
            ):
                with self.subTest(data=data):
                    self.assertEqual(self.client.post(reverse("goals:create"), data).status_code, 200)
        self.assertEqual(SavingsGoal.objects.count(), 0)

    def test_edit_goal(self):
        g = goal(self.user)
        with frozen_today():
            self.client.post(reverse("goals:edit", args=[g.pk]), {"name": "Laptop Pro", "target_amount": "2000.00", "deadline": ""})
        g.refresh_from_db()
        self.assertEqual((g.name, g.target_amount), ("Laptop Pro", Decimal("2000.00")))

    def test_add_edit_delete_contribution(self):
        g = goal(self.user)
        with frozen_today():
            self.client.post(reverse("goals:contribution_create", args=[g.pk]), {"amount": "250.00", "date": "2026-12-10"})
            c = GoalContribution.objects.get()
            self.assertEqual(c.amount, Decimal("250.00"))
            self.client.post(reverse("goals:contribution_edit", args=[c.pk]), {"amount": "300.00", "date": "2026-12-11"})
            c.refresh_from_db()
            self.assertEqual((c.amount, c.date), (Decimal("300.00"), D(2026, 12, 11)))
            self.assertEqual(services.goal_progress(g)["saved"], Decimal("300.00"))
            self.client.post(reverse("goals:contribution_delete", args=[c.pk]))
        self.assertFalse(GoalContribution.objects.exists())
        self.assertEqual(services.goal_progress(g)["saved"], Decimal("0.00"))

    def test_contribution_validation(self):
        g = goal(self.user)
        with frozen_today():
            for data in ({"amount": "0", "date": "2026-12-10"}, {"amount": "10", "date": "2026-12-20"}, {"amount": "x", "date": "2026-12-10"}):
                with self.subTest(data=data):
                    self.assertEqual(self.client.post(reverse("goals:contribution_create", args=[g.pk]), data).status_code, 200)
        self.assertFalse(GoalContribution.objects.exists())

    def test_archived_goal_blocks_new_contributions(self):
        g = goal(self.user, is_archived=True)
        with frozen_today():
            self.client.post(reverse("goals:contribution_create", args=[g.pk]), {"amount": "10", "date": "2026-12-10"})
        self.assertFalse(GoalContribution.objects.exists())

    def test_archive_and_restore(self):
        g = goal(self.user)
        self.client.post(reverse("goals:toggle_archive", args=[g.pk]))
        g.refresh_from_db()
        self.assertTrue(g.is_archived)
        self.client.post(reverse("goals:toggle_archive", args=[g.pk]))
        g.refresh_from_db()
        self.assertFalse(g.is_archived)

    def test_delete_goal_removes_its_contributions(self):
        g = goal(self.user)
        contribute(g, "10.00")
        self.client.post(reverse("goals:delete", args=[g.pk]))
        self.assertFalse(SavingsGoal.objects.exists())
        self.assertFalse(GoalContribution.objects.exists())

    def test_ownership_of_goals_and_contributions(self):
        other = make_user("other@example.com")
        g = goal(other)
        c = contribute(g, "10.00")
        for url in (
            reverse("goals:detail", args=[g.pk]), reverse("goals:edit", args=[g.pk]), reverse("goals:delete", args=[g.pk]),
            reverse("goals:contribution_create", args=[g.pk]), reverse("goals:contribution_edit", args=[c.pk]),
            reverse("goals:contribution_delete", args=[c.pk]),
        ):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(reverse("goals:contribution_delete", args=[c.pk])).status_code, 404)
        self.assertTrue(GoalContribution.objects.filter(pk=c.pk).exists())

    def test_detail_page_shows_real_numbers(self):
        g = goal(self.user, target="1000.00")
        contribute(g, "250.00")
        response = self.client.get(reverse("goals:detail", args=[g.pk]))
        self.assertContains(response, "Rs 250.00")
        self.assertContains(response, "25%")
