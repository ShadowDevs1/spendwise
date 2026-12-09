"""Sample data for the `seed_demo_data` command (demo user only).

This module only *describes* the rows. It never touches the database, so it is easy to read and
to test. Every date is worked out from the `today` it is given (the command passes Django's
current local date, `apps.core.dates.today()`), and every amount is in PKR.

How the command recognises rows it already created (so a second run adds nothing):
  * transactions: same user + kind + description (each description below is unique)
  * budgets:      same user + month + category (the database already enforces this)
  * goals:        same user + name; contributions are only added to a goal that has none
"""
import datetime
from dataclasses import dataclass

from apps.core import dates
from apps.core.money import quantize_money

DEMO_EMAIL = "demo@spendwise.test"

MONTH_NAMES = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

# How many months of history to create: two full months before this one, plus this month.
MONTHS_BACK = (2, 1, 0)

# --- Recurring monthly items --------------------------------------------------------------
# (label, category, day of month, payment method, income source, {months_back: amount in PKR})
# A month that is missing from the dict simply has no such row. Days stay <= 28 so they exist
# in every month. In the current month the day is capped at today's day, so nothing is
# dated in the future by accident.
INCOME_ITEMS = (
    ("Monthly salary", "Salary", 1, "bank_transfer", "Employer payroll", {2: 120000, 1: 120000, 0: 120000}),
    ("Freelance web project", "Freelance", 12, "bank_transfer", "Freelance client", {2: 35000, 1: 28000, 0: 22000}),
    ("Birthday gift", "Gift", 18, "cash", "Family", {1: 5000}),
)

EXPENSE_ITEMS = (
    ("House rent", "Rent", 3, "bank_transfer", {2: 35000, 1: 35000, 0: 35000}),
    ("Groceries (week 1)", "Food", 5, "cash", {2: 6100, 1: 6700, 0: 6400}),
    ("Groceries (week 3)", "Food", 17, "cash", {2: 5600, 1: 6300, 0: 5900}),
    ("Dining out", "Food", 12, "card", {2: 4200, 1: 5400, 0: 4800}),
    ("Tea and snacks", "Food", 9, "cash", {2: 3100, 1: 4700, 0: 3600}),
    ("Fuel", "Transport", 7, "cash", {2: 4200, 1: 4800, 0: 4500}),
    ("Ride-hailing fares", "Transport", 15, "mobile_wallet", {2: 1900, 1: 2300, 0: 1850}),
    ("Streaming subscription", "Entertainment", 2, "card", {2: 1200, 1: 1200, 0: 1200}),
    ("Movie night", "Entertainment", 14, "card", {2: 2000, 0: 2400}),
    ("Weekend outing", "Entertainment", 20, "cash", {1: 3200, 0: 2800}),
    ("Electricity bill", "Other", 10, "bank_transfer", {2: 9400, 1: 8200, 0: 7800}),
    ("Internet bill", "Other", 6, "bank_transfer", {2: 3500, 1: 3500, 0: 3500}),
    ("Pharmacy", "Health", 11, "cash", {2: 1400, 0: 2100}),
    ("Clinic visit", "Health", 19, "cash", {1: 3500}),
    ("Course book", "Books", 13, "card", {1: 2800}),
)

# One bill that is due a few days from now: it shows as "upcoming" and is not counted in totals
# until its date arrives (T1). Its description has no month in it, so it is created only once.
UPCOMING_EXPENSE = ("Annual car insurance premium", "Other", 5, "bank_transfer", 12500)

# --- Budgets: (expense category or None for the overall budget, {months_back: amount}) -----
BUDGET_ITEMS = (
    (None, {2: 100000, 1: 100000, 0: 95000}),
    ("Food", {2: 25000, 1: 25000, 0: 25000}),
    ("Transport", {2: 10000, 1: 10000, 0: 10000}),
    ("Entertainment", {2: 5000, 1: 5000, 0: 5000}),
    ("Rent", {2: 35000, 1: 35000, 0: 35000}),
)

# --- Savings goals: (name, target, deadline in N days from today or None,
#                     {months_back: (contribution amount, day of month)}) -------------------
GOAL_ITEMS = (
    ("Emergency fund", 300000, 300, {2: (20000, 2), 1: (20000, 2), 0: (20000, 2)}),
    ("Laptop upgrade", 180000, 150, {2: (25000, 20), 1: (30000, 20), 0: (35000, 7)}),
    ("Family trip to Hunza", 150000, 210, {1: (10000, 16), 0: (12500, 9)}),
    ("New phone", 60000, None, {2: (30000, 22), 1: (30000, 22)}),
)


@dataclass(frozen=True)
class TransactionSpec:
    kind: str
    category: str
    description: str
    amount: object  # Decimal
    date: datetime.date
    payment_method: str
    source: str = ""


@dataclass(frozen=True)
class BudgetSpec:
    month: datetime.date
    category: object  # category name, or None for the overall budget
    amount: object  # Decimal


@dataclass(frozen=True)
class ContributionSpec:
    amount: object  # Decimal
    date: datetime.date


@dataclass(frozen=True)
class GoalSpec:
    name: str
    target_amount: object  # Decimal
    deadline: object  # date or None
    contributions: tuple


@dataclass(frozen=True)
class Plan:
    transactions: tuple
    budgets: tuple
    goals: tuple


def _month_first(today, months_back):
    return dates.add_months(dates.month_start(today), -months_back)


def _on(today, months_back, day):
    """The date for `day` of the month `months_back` months ago (never after `today`)."""
    if not 1 <= day <= 28:
        raise ValueError("Demo days must be between 1 and 28.")
    if months_back == 0:
        day = min(day, today.day)
    return _month_first(today, months_back).replace(day=day)


def _label(month_first):
    return f"{MONTH_NAMES[month_first.month - 1]} {month_first.year}"


def build_plan(today) -> Plan:
    """Everything the demo user should have, with dates relative to `today`."""
    transactions = []
    for back in MONTHS_BACK:
        first = _month_first(today, back)
        label = _label(first)
        for name, category, day, payment, source, amounts in INCOME_ITEMS:
            if back in amounts:
                transactions.append(
                    TransactionSpec("income", category, f"{name} - {label}", quantize_money(amounts[back]),
                                    _on(today, back, day), payment, source)
                )
        for name, category, day, payment, amounts in EXPENSE_ITEMS:
            if back in amounts:
                transactions.append(
                    TransactionSpec("expense", category, f"{name} - {label}", quantize_money(amounts[back]),
                                    _on(today, back, day), payment)
                )
    name, category, in_days, payment, amount = UPCOMING_EXPENSE
    transactions.append(
        TransactionSpec("expense", category, name, quantize_money(amount),
                        today + datetime.timedelta(days=in_days), payment)
    )

    budgets = tuple(
        BudgetSpec(_month_first(today, back), category, quantize_money(amount))
        for category, amounts in BUDGET_ITEMS
        for back, amount in amounts.items()
    )

    goals = tuple(
        GoalSpec(
            name=name,
            target_amount=quantize_money(target),
            deadline=None if days is None else today + datetime.timedelta(days=days),
            contributions=tuple(
                ContributionSpec(quantize_money(amount), _on(today, back, day))
                for back, (amount, day) in contributions.items()
            ),
        )
        for name, target, days, contributions in GOAL_ITEMS
    )
    return Plan(tuple(transactions), budgets, goals)
