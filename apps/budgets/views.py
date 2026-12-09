from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from apps.core import dates

from . import services
from .forms import BudgetForm
from .models import Budget


@login_required
def budget_list(request):
    this_month = dates.month_start(dates.today())
    month = dates.parse_month(request.GET.get("month"), default=this_month)
    rows = services.month_budgets(request.user, month)
    return render(
        request,
        "budgets/budget_list.html",
        {
            "month": month,
            "prev_month": dates.add_months(month, -1),
            "next_month": dates.add_months(month, 1),
            "overall": next((r for r in rows if r["budget"].is_overall), None),
            "category_rows": [r for r in rows if not r["budget"].is_overall],
            "threshold": request.user.profile.alert_threshold,
            "has_any": bool(rows),
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def budget_create(request):
    initial = {}
    month_param = request.GET.get("month")
    if month_param:
        initial["month"] = dates.parse_month(month_param).strftime("%Y-%m")
    form = BudgetForm(request.POST or None, user=request.user, initial=initial)
    if request.method == "POST" and form.is_valid():
        budget = form.save()
        messages.success(request, "Budget saved.")
        return redirect(f"/budgets/?month={budget.month:%Y-%m}")
    return render(request, "budgets/budget_form.html", {"form": form, "editing": False})


@login_required
@require_http_methods(["GET", "POST"])
def budget_edit(request, pk):
    budget = get_object_or_404(Budget.objects.for_user(request.user).select_related("category"), pk=pk)
    form = BudgetForm(request.POST or None, instance=budget, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Budget updated.")
        return redirect(f"/budgets/?month={budget.month:%Y-%m}")
    return render(request, "budgets/budget_form.html", {"form": form, "editing": True, "budget": budget})


@login_required
@require_http_methods(["GET", "POST"])
def budget_delete(request, pk):
    budget = get_object_or_404(Budget.objects.for_user(request.user).select_related("category"), pk=pk)
    if request.method == "POST":
        month = budget.month
        budget.delete()
        messages.success(request, "Budget deleted.")
        return redirect(f"/budgets/?month={month:%Y-%m}")
    return render(request, "budgets/budget_confirm_delete.html", {"budget": budget})
