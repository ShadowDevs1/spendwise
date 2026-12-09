from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, RestrictedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from apps.core import dates

from . import services
from .forms import CategoryForm, TransactionFilterForm, TransactionForm
from .models import Category, Transaction


# ----------------------------------------------------------------------------- categories
@login_required
def category_list(request):
    cats = Category.objects.for_user(request.user)
    return render(
        request,
        "transactions/category_list.html",
        {
            "expense_categories": cats.filter(kind="expense"),
            "income_categories": cats.filter(kind="income"),
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def category_create(request):
    form = CategoryForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Category “{form.instance.name}” added.")
        return redirect("transactions:category_list")
    return render(request, "transactions/category_form.html", {"form": form, "editing": False})


@login_required
@require_http_methods(["GET", "POST"])
def category_edit(request, pk):
    category = get_object_or_404(Category.objects.for_user(request.user), pk=pk)
    form = CategoryForm(request.POST or None, instance=category, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Category updated.")
        return redirect("transactions:category_list")
    return render(request, "transactions/category_form.html", {"form": form, "editing": True, "category": category})


@login_required
@require_http_methods(["GET", "POST"])
def category_delete(request, pk):
    category = get_object_or_404(Category.objects.for_user(request.user), pk=pk)
    in_use = category.transactions.count()
    budgets = category.budgets.count()
    if request.method == "POST":
        if in_use:
            messages.error(request, f"“{category.name}” is used by {in_use} transaction(s) and cannot be deleted.")
            return redirect("transactions:category_list")
        try:
            category.delete()
        except RestrictedError:
            messages.error(request, "This category is still in use and cannot be deleted.")
            return redirect("transactions:category_list")
        messages.success(request, "Category deleted.")
        return redirect("transactions:category_list")
    return render(
        request,
        "transactions/category_confirm_delete.html",
        {"category": category, "in_use": in_use, "budgets": budgets},
    )


# --------------------------------------------------------------------------- transactions
def _filtered_transactions(request):
    form = TransactionFilterForm(request.GET or None, user=request.user)
    qs = Transaction.objects.for_user(request.user).select_related("category")
    if form.is_valid():
        d = form.cleaned_data
        if d["q"]:
            term = d["q"].strip()
            qs = qs.filter(
                Q(description__icontains=term) | Q(category__name__icontains=term) | Q(source__icontains=term)
            )
        if d["kind"]:
            qs = qs.filter(kind=d["kind"])
        if d["category"]:
            qs = qs.filter(category=d["category"])
        if d["date_from"]:
            qs = qs.filter(date__gte=d["date_from"])
        if d["date_to"]:
            qs = qs.filter(date__lte=d["date_to"])
        if d["status"] == "counted":
            qs = qs.counted()
        elif d["status"] == "upcoming":
            qs = qs.upcoming()
    return form, qs


@login_required
def transaction_list(request):
    form, qs = _filtered_transactions(request)
    page = Paginator(qs, 20).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    has_any = Transaction.objects.for_user(request.user).exists()
    return render(
        request,
        "transactions/transaction_list.html",
        {
            "form": form,
            "page": page,
            "totals": services.totals(qs.counted()),
            "result_count": qs.count(),
            "has_any": has_any,
            "filtering": bool(any(v for k, v in request.GET.items() if k != "page")),
            "querystring": params.urlencode(),
            "today": dates.today(),
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def transaction_create(request):
    form = TransactionForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        txn = form.save()
        if txn.is_upcoming:
            messages.success(request, "Upcoming transaction saved. It counts in totals from its date.")
        else:
            messages.success(request, "Transaction added.")
        return redirect("transactions:list")
    return render(request, "transactions/transaction_form.html", {"form": form, "editing": False})


@login_required
@require_http_methods(["GET", "POST"])
def transaction_edit(request, pk):
    txn = get_object_or_404(Transaction.objects.for_user(request.user), pk=pk)
    form = TransactionForm(request.POST or None, instance=txn, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Transaction updated.")
        return redirect("transactions:list")
    return render(request, "transactions/transaction_form.html", {"form": form, "editing": True, "txn": txn})


@login_required
@require_http_methods(["GET", "POST"])
def transaction_delete(request, pk):
    txn = get_object_or_404(Transaction.objects.for_user(request.user), pk=pk)
    if request.method == "POST":
        txn.delete()
        messages.success(request, "Transaction deleted.")
        return redirect("transactions:list")
    return render(request, "transactions/transaction_confirm_delete.html", {"txn": txn})
