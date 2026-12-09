"""Add realistic sample data for the demo user (demo@spendwise.test) and nobody else.

Safe to run repeatedly: rows that already exist are skipped, and nothing is ever edited or
deleted. Every row is checked with the model's own `full_clean()` before it is saved, so the same
rules the forms use (category type must match, dates, amounts, archived goals ...) apply here.
All work happens in one database transaction: if anything fails, nothing is saved.

Run `python manage.py create_demo_user` first.
"""
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.budgets.models import Budget
from apps.core import dates
from apps.goals.models import GoalContribution, SavingsGoal
from apps.transactions.demo_data import DEMO_EMAIL, build_plan
from apps.transactions.models import Category, Transaction
from apps.transactions.services import seed_default_categories


def _save(instance, label):
    """Validate with the real model rules, then save. A failure stops the whole command."""
    try:
        instance.full_clean()
    except ValidationError as exc:
        raise CommandError(f"Sample {label} was rejected by validation: {' '.join(exc.messages)}")
    instance.save()


class Command(BaseCommand):
    help = (
        "Add sample transactions, budgets, savings goals and goal contributions (PKR) for "
        f"{DEMO_EMAIL} only. Safe to run repeatedly; never edits or deletes anything."
    )

    def handle(self, *args, **options):
        user = get_user_model().objects.filter(email=DEMO_EMAIL).first()
        if user is None:
            raise CommandError(f"{DEMO_EMAIL} does not exist. Run 'python manage.py create_demo_user' first.")

        plan = build_plan(dates.today())
        created = {"transactions": 0, "budgets": 0, "goals": 0, "contributions": 0}
        skipped = dict.fromkeys(created, 0)

        with transaction.atomic():
            seed_default_categories(user)  # only adds default categories the demo user lacks
            categories = {(c.kind, c.name.lower()): c for c in Category.objects.filter(user=user)}

            def category_for(kind, name):
                category = categories.get((kind, name.lower()))
                if category is None:
                    raise CommandError(f"The demo user has no {kind} category named '{name}'.")
                return category

            for spec in plan.transactions:
                if Transaction.objects.filter(user=user, kind=spec.kind, description=spec.description).exists():
                    skipped["transactions"] += 1
                    continue
                _save(
                    Transaction(
                        user=user,
                        kind=spec.kind,
                        amount=spec.amount,
                        date=spec.date,
                        description=spec.description,
                        category=category_for(spec.kind, spec.category),
                        payment_method=spec.payment_method,
                        source=spec.source,
                    ),
                    f"transaction '{spec.description}'",
                )
                created["transactions"] += 1

            for spec in plan.budgets:
                category = category_for("expense", spec.category) if spec.category else None
                if Budget.objects.filter(user=user, month=spec.month, category=category).exists():
                    skipped["budgets"] += 1
                    continue
                _save(
                    Budget(user=user, month=spec.month, category=category, amount=spec.amount),
                    f"budget for {spec.month:%Y-%m} ({spec.category or 'overall'})",
                )
                created["budgets"] += 1

            for spec in plan.goals:
                goal = SavingsGoal.objects.filter(user=user, name__iexact=spec.name).first()
                if goal is None:
                    goal = SavingsGoal(
                        user=user, name=spec.name, target_amount=spec.target_amount, deadline=spec.deadline
                    )
                    _save(goal, f"goal '{spec.name}'")
                    created["goals"] += 1
                else:
                    skipped["goals"] += 1
                # Contributions have no description to match on, so they are only added to a goal
                # that has none yet. An archived goal cannot take new contributions at all.
                if goal.is_archived or goal.contributions.exists():
                    skipped["contributions"] += len(spec.contributions)
                    continue
                for contribution in spec.contributions:
                    _save(
                        GoalContribution(goal=goal, amount=contribution.amount, date=contribution.date),
                        f"contribution to '{spec.name}'",
                    )
                    created["contributions"] += 1

        self.stdout.write(f"Demo data for {DEMO_EMAIL} (dates relative to {dates.today():%Y-%m-%d}):")
        for name in created:
            self.stdout.write(f"  {name:<14} created {created[name]:>3}, already there {skipped[name]:>3}")
        if not any(created.values()):
            self.stdout.write(self.style.SUCCESS("Nothing to add: the demo data is already in place."))
        else:
            self.stdout.write(self.style.SUCCESS("Done."))
