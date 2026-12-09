from decimal import Decimal

from django.db.models import Sum

from apps.core.money import percent_down, quantize_money

from .models import GoalContribution, SavingsGoal

ZERO = Decimal("0.00")


def total_saved(user) -> Decimal:
    """Everything the user has put toward goals (archived goals included). Never an expense."""
    agg = GoalContribution.objects.for_user(user).aggregate(total=Sum("amount"))
    return quantize_money(agg["total"] or ZERO)


def goal_progress(goal: SavingsGoal) -> dict:
    agg = goal.contributions.aggregate(total=Sum("amount"))
    saved = quantize_money(agg["total"] or ZERO)
    target = goal.target_amount
    return {
        "goal": goal,
        "saved": saved,
        "target": target,
        "remaining": quantize_money(max(ZERO, target - saved)),
        "excess": quantize_money(max(ZERO, saved - target)),
        "percent": min(100, percent_down(saved, target)),
        "complete": saved >= target,
    }
