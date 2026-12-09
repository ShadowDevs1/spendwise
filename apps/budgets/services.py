"""Budget status rules (DATABASE_DESIGN.md, Calculation rules). Exact Decimal comparison, no rounding."""
from decimal import Decimal

from apps.core.money import percent_down, quantize_money
from apps.transactions import services as txn_services

from .models import Budget

WITHIN, WARNING, LIMIT, OVER = "within", "warning", "limit", "over"
STATUS_LABELS = {
    WITHIN: "Within budget",
    WARNING: "Approaching limit",
    LIMIT: "Limit reached",
    OVER: "Over budget",
}


def budget_status(spent: Decimal, amount: Decimal, threshold: int) -> str:
    spent, amount = Decimal(spent), Decimal(amount)
    if spent > amount:
        return OVER
    if spent == amount:
        return LIMIT
    # Warning: at or above threshold% of the amount, and still below the amount.
    if spent * 100 >= amount * threshold:
        return WARNING
    return WITHIN


def evaluate(budget: Budget, spent: Decimal, threshold: int) -> dict:
    spent = quantize_money(spent)
    percent = percent_down(spent, budget.amount)
    return {
        "budget": budget,
        "name": budget.category.name if budget.category_id else "Overall monthly budget",
        "color": budget.category.color if budget.category_id else "#1E40AF",
        "amount": budget.amount,
        "spent": spent,
        "remaining": quantize_money(budget.amount - spent),
        "over_by": quantize_money(spent - budget.amount) if spent > budget.amount else Decimal("0.00"),
        "percent": percent,
        "bar": min(100, percent),
        "status": budget_status(spent, budget.amount, threshold),
        "status_label": STATUS_LABELS[budget_status(spent, budget.amount, threshold)],
    }


def month_budgets(user, month_first):
    """All of the user's budgets for a month with calculated progress. Overall budget first."""
    threshold = user.profile.alert_threshold
    budgets = list(Budget.objects.for_user(user).filter(month=month_first).select_related("category"))
    rows = []
    for b in budgets:
        if b.category_id:
            spent = txn_services.spent_on_category(user, b.category, month_first)
        else:
            spent = txn_services.spent_overall(user, month_first)
        rows.append(evaluate(b, spent, threshold))
    rows.sort(key=lambda r: (r["budget"].category_id is not None, r["name"].lower()))
    return rows
