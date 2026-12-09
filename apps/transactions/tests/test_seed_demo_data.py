"""seed_demo_data: demo user only, safe to repeat, never edits or deletes, uses the real rules."""
import datetime
from decimal import Decimal
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from apps.budgets import services as budget_services
from apps.budgets.models import Budget
from apps.core import dates
from apps.core.testing import cat, frozen_today, make_txn, make_user
from apps.goals.models import GoalContribution, SavingsGoal
from apps.transactions.demo_data import DEMO_EMAIL
from apps.transactions.models import Category, Transaction

D = datetime.date


def run(command="seed_demo_data"):
    out = StringIO()
    call_command(command, stdout=out)
    return out.getvalue()


def counts(user):
    return {
        "categories": Category.objects.filter(user=user).count(),
        "transactions": Transaction.objects.filter(user=user).count(),
        "budgets": Budget.objects.filter(user=user).count(),
        "goals": SavingsGoal.objects.filter(user=user).count(),
        "contributions": GoalContribution.objects.filter(goal__user=user).count(),
    }


class SeedDemoDataTests(TestCase):
    def setUp(self):
        run("create_demo_user")
        self.demo = get_user_model().objects.get(email=DEMO_EMAIL)

    def test_requires_the_demo_user(self):
        self.demo.delete()
        with self.assertRaises(CommandError):
            run()

    def test_creates_all_four_kinds_of_data(self):
        with frozen_today(D(2026, 12, 10)):
            run()
        c = counts(self.demo)
        self.assertGreater(c["transactions"], 30)
        self.assertGreater(c["budgets"], 5)
        self.assertEqual(c["goals"], 4)
        self.assertGreater(c["contributions"], 5)

    def test_rows_follow_the_model_rules(self):
        with frozen_today(D(2026, 12, 10)):
            run()
            for t in Transaction.objects.filter(user=self.demo):
                t.full_clean()
                self.assertEqual(t.category.kind, t.kind)
                self.assertEqual(t.category.user_id, self.demo.id)
                self.assertGreater(t.amount, 0)
                self.assertTrue(t.kind == "income" or t.source == "")
            for b in Budget.objects.filter(user=self.demo):
                self.assertEqual(b.month.day, 1)
                if b.category_id:
                    self.assertEqual(b.category.kind, "expense")
            for contribution in GoalContribution.objects.filter(goal__user=self.demo):
                self.assertLessEqual(contribution.date, dates.today())
        self.assertEqual(self.demo.profile.currency, "PKR")

    def test_one_upcoming_bill_and_nothing_else_in_the_future(self):
        with frozen_today(D(2026, 12, 10)):
            run()
            upcoming = list(Transaction.objects.for_user(self.demo).upcoming())
        self.assertEqual(len(upcoming), 1)
        self.assertEqual(upcoming[0].date, D(2026, 12, 15))

    def test_running_twice_adds_nothing(self):
        with frozen_today(D(2026, 12, 10)):
            run()
            first = counts(self.demo)
            ids = set(Transaction.objects.filter(user=self.demo).values_list("id", flat=True))
            second_output = run()
        self.assertEqual(counts(self.demo), first)
        self.assertEqual(set(Transaction.objects.filter(user=self.demo).values_list("id", flat=True)), ids)
        self.assertIn("already in place", second_output)

    def test_running_on_a_later_day_in_the_same_month_adds_nothing(self):
        with frozen_today(D(2026, 12, 10)):
            run()
        first = counts(self.demo)
        with frozen_today(D(2026, 12, 27)):
            run()
        self.assertEqual(counts(self.demo), first)

    def test_dates_are_relative_and_work_across_month_ends(self):
        for today in (D(2027, 3, 1), D(2028, 2, 29), D(2027, 1, 31)):
            with self.subTest(today=today), frozen_today(today):
                # Start clean so each date is checked on its own (test code only; the command never deletes).
                Transaction.objects.filter(user=self.demo).delete()
                Budget.objects.filter(user=self.demo).delete()
                SavingsGoal.objects.filter(user=self.demo).delete()
                run()
                self.assertEqual(Transaction.objects.for_user(self.demo).upcoming().count(), 1)
                self.assertEqual(Transaction.objects.for_user(self.demo).counted().count(), 45)
                self.assertTrue(Budget.objects.filter(user=self.demo, month=dates.month_start(today)).exists())

    def test_current_month_budgets_show_a_mix_of_statuses(self):
        with frozen_today(D(2026, 12, 10)):
            run()
            rows = budget_services.month_budgets(self.demo, D(2026, 12, 1))
        status = {r["name"]: r["status"] for r in rows}
        self.assertEqual(status["Overall monthly budget"], budget_services.WARNING)
        self.assertEqual(status["Food"], budget_services.WARNING)
        self.assertEqual(status["Transport"], budget_services.WITHIN)
        self.assertEqual(status["Entertainment"], budget_services.OVER)
        self.assertEqual(status["Rent"], budget_services.LIMIT)

    def test_never_edits_or_deletes_existing_rows(self):
        with frozen_today(D(2026, 12, 10)):
            run()
            txn = Transaction.objects.filter(user=self.demo, description__startswith="Fuel").first()
            txn.amount = Decimal("1.00")
            txn.save()
            budget = Budget.objects.filter(user=self.demo, category__isnull=True).first()
            budget.amount = Decimal("1.00")
            budget.save()
            GoalContribution.objects.filter(goal__user=self.demo).first().delete()
            before = counts(self.demo)
            run()
        txn.refresh_from_db()
        budget.refresh_from_db()
        self.assertEqual(txn.amount, Decimal("1.00"))
        self.assertEqual(budget.amount, Decimal("1.00"))
        self.assertEqual(counts(self.demo), before)

    def test_other_users_are_never_touched(self):
        other = make_user("someone@example.com")
        make_txn(other, "expense", 500, D(2026, 12, 1), cat(other, "Food"), "my own lunch")
        before_other = counts(other)
        with frozen_today(D(2026, 12, 10)):
            run()
        self.assertEqual(counts(other), before_other)
        self.assertEqual(Transaction.objects.filter(user=other).count(), 1)
        self.assertEqual(get_user_model().objects.count(), 2)
        self.assertFalse(Transaction.objects.filter(user=other).exclude(description="my own lunch").exists())
        # the other user's own data is not mixed in either
        self.assertFalse(Budget.objects.filter(user=other).exists())
        self.assertFalse(SavingsGoal.objects.filter(user=other).exists())
