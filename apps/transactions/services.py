"""Money calculations. Everything is Decimal; only counted rows (date <= today) are summed (T1)."""
from decimal import Decimal

from django.db import transaction as db_transaction
from django.db.models import Q, Sum

from apps.core import dates
from apps.core.money import percent_down, quantize_money

from .defaults import DEFAULT_EXPENSE_CATEGORIES, DEFAULT_INCOME_CATEGORIES
from .models import KIND_EXPENSE, KIND_INCOME, Category, Transaction

ZERO = Decimal("0.00")


def seed_default_categories(user) -> int:
    """Create the default categories for `user`. Safe to run twice: existing names are skipped."""
    created = 0
    with db_transaction.atomic():
        for kind, rows in ((KIND_EXPENSE, DEFAULT_EXPENSE_CATEGORIES), (KIND_INCOME, DEFAULT_INCOME_CATEGORIES)):
            for name, color, icon in rows:
                if Category.objects.filter(user=user, kind=kind, name__iexact=name).exists():
                    continue
                Category.objects.create(user=user, kind=kind, name=name, color=color, icon=icon)
                created += 1
    return created


def totals(queryset) -> dict:
    """Income, expense and net of a transaction queryset (caller decides which rows count)."""
    agg = queryset.aggregate(
        income=Sum("amount", filter=Q(kind=KIND_INCOME)),
        expense=Sum("amount", filter=Q(kind=KIND_EXPENSE)),
    )
    income = quantize_money(agg["income"] or ZERO)
    expense = quantize_money(agg["expense"] or ZERO)
    return {"income": income, "expense": expense, "net": quantize_money(income - expense)}


def month_totals(user, month_first):
    qs = (
        Transaction.objects.for_user(user)
        .counted()
        .filter(date__gte=month_first, date__lt=dates.next_month_start(month_first))
    )
    return totals(qs)


def all_time_totals(user):
    return totals(Transaction.objects.for_user(user).counted())


def expense_by_category(user, month_first):
    """Counted expenses of the month grouped by category, biggest first, with share %."""
    rows = list(
        Transaction.objects.for_user(user)
        .counted()
        .filter(kind=KIND_EXPENSE, date__gte=month_first, date__lt=dates.next_month_start(month_first))
        .values("category_id", "category__name", "category__color")
        .annotate(total=Sum("amount"))
        .order_by("-total", "category__name")
    )
    grand = sum((r["total"] for r in rows), ZERO)
    result = []
    for r in rows:
        total = quantize_money(r["total"])
        share = percent_down(total, grand)
        result.append(
            {
                "category_id": r["category_id"],
                "name": r["category__name"],
                "color": r["category__color"],
                "total": total,
                "share": share,
            }
        )
    return result


def spent_on_category(user, category, month_first):
    """Counted expenses of one category inside one month (budget 'spent')."""
    agg = (
        Transaction.objects.for_user(user)
        .counted()
        .filter(kind=KIND_EXPENSE, category=category, date__gte=month_first, date__lt=dates.next_month_start(month_first))
        .aggregate(total=Sum("amount"))
    )
    return quantize_money(agg["total"] or ZERO)


def spent_overall(user, month_first):
    """ALL counted expenses of the month (overall budget 'spent')."""
    return month_totals(user, month_first)["expense"]


def monthly_series(user, end_month_first, count=6):
    """Income and expense for `count` months ending at `end_month_first`, oldest first."""
    series = []
    for offset in range(-(count - 1), 1):
        first = dates.add_months(end_month_first, offset)
        t = month_totals(user, first)
        series.append({"month": first, "income": t["income"], "expense": t["expense"]})
    top = max([s["income"] for s in series] + [s["expense"] for s in series] + [ZERO])
    for s in series:
        s["income_pct"] = int(s["income"] * 100 / top) if top > 0 else 0
        s["expense_pct"] = int(s["expense"] * 100 / top) if top > 0 else 0
    return series
