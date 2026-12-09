import csv

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import render

from apps.budgets.services import month_budgets
from apps.core import dates
from apps.transactions import services
from apps.transactions.models import Transaction


def _month_from_request(request):
    this_month = dates.month_start(dates.today())
    return this_month, dates.parse_month(request.GET.get("month"), default=this_month)


@login_required
def summary(request):
    this_month, month = _month_from_request(request)
    next_month = dates.add_months(month, 1)
    user = request.user
    totals = services.month_totals(user, month)
    categories = services.expense_by_category(user, month)
    income_rows = (
        Transaction.objects.for_user(user)
        .counted()
        .filter(kind="income", date__gte=month, date__lt=dates.next_month_start(month))
        .values("category__name", "category__color")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )
    count = (
        Transaction.objects.for_user(user)
        .counted()
        .filter(date__gte=month, date__lt=dates.next_month_start(month))
        .count()
    )
    return render(
        request,
        "reports/summary.html",
        {
            "month": month,
            "prev_month": dates.add_months(month, -1),
            "next_month": next_month if next_month <= this_month else None,
            "totals": totals,
            "categories": categories,
            "income_rows": income_rows,
            "txn_count": count,
            "budget_rows": month_budgets(user, month),
            "threshold": user.profile.alert_threshold,
        },
    )


@login_required
def export_csv(request):
    """CSV of the user's own counted-and-upcoming transactions for one month (or all with ?month=all)."""
    user = request.user
    qs = Transaction.objects.for_user(user).select_related("category").order_by("date", "id")
    label = "all"
    if request.GET.get("month") != "all":
        _, month = _month_from_request(request)
        qs = qs.filter(date__gte=month, date__lt=dates.next_month_start(month))
        label = month.strftime("%Y-%m")
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="spendwise-transactions-{label}.csv"'
    response.write("\ufeff")  # lets Excel open UTF-8 correctly
    writer = csv.writer(response)
    writer.writerow(["Date", "Type", "Category", "Description", "Amount", "Currency", "Payment method", "Source", "Status"])
    for t in qs:
        writer.writerow(
            [
                t.date.isoformat(),
                t.kind,
                _safe(t.category.name),
                _safe(t.description),
                f"{t.amount:.2f}",
                user.profile.currency,
                t.get_payment_method_display(),
                _safe(t.source),
                "upcoming" if t.is_upcoming else "counted",
            ]
        )
    return response


def _safe(value: str) -> str:
    """Stop spreadsheet formula injection: text starting with = + - @ is prefixed with an apostrophe."""
    if value and value[0] in "=+-@\t\r":
        return "'" + value
    return value
