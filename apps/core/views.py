from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.core import dates
from apps.goals.services import total_saved
from apps.transactions import services
from apps.transactions.models import Transaction


@login_required
def dashboard(request):
    """The real dashboard. Every figure is calculated from the user's own database rows."""
    user = request.user
    this_month = dates.month_start(dates.today())
    month = dates.parse_month(request.GET.get("month"), default=this_month)
    prev_month = dates.add_months(month, -1)
    next_month = dates.add_months(month, 1)

    totals = services.month_totals(user, month)
    all_time = services.all_time_totals(user)
    categories = services.expense_by_category(user, month)
    series = services.monthly_series(user, month, count=6)
    recent = Transaction.objects.for_user(user).select_related("category")[:8]
    upcoming = Transaction.objects.for_user(user).upcoming().count()
    has_any = Transaction.objects.for_user(user).exists()

    return render(
        request,
        "core/home.html",
        {
            "month": month,
            "prev_month": prev_month,
            "next_month": next_month if next_month <= this_month else None,
            "is_current_month": month == this_month,
            "totals": totals,
            "all_time": all_time,
            "saved": total_saved(user),
            "categories": categories,
            "series": series,
            "has_series_data": any(s["income"] or s["expense"] for s in series),
            "recent": recent,
            "upcoming_count": upcoming,
            "has_any": has_any,
        },
    )
