from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from . import services
from .forms import ContributionForm, GoalForm
from .models import GoalContribution, SavingsGoal


@login_required
def goal_list(request):
    goals = SavingsGoal.objects.for_user(request.user)
    active = [services.goal_progress(g) for g in goals.filter(is_archived=False)]
    archived = [services.goal_progress(g) for g in goals.filter(is_archived=True)]
    return render(
        request,
        "goals/goal_list.html",
        {"active": active, "archived": archived, "saved": services.total_saved(request.user)},
    )


@login_required
@require_http_methods(["GET", "POST"])
def goal_create(request):
    form = GoalForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        goal = form.save()
        messages.success(request, "Savings goal created.")
        return redirect("goals:detail", pk=goal.pk)
    return render(request, "goals/goal_form.html", {"form": form, "editing": False})


@login_required
@require_http_methods(["GET", "POST"])
def goal_edit(request, pk):
    goal = get_object_or_404(SavingsGoal.objects.for_user(request.user), pk=pk)
    form = GoalForm(request.POST or None, instance=goal, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Goal updated.")
        return redirect("goals:detail", pk=goal.pk)
    return render(request, "goals/goal_form.html", {"form": form, "editing": True, "goal": goal})


@login_required
def goal_detail(request, pk):
    goal = get_object_or_404(SavingsGoal.objects.for_user(request.user), pk=pk)
    return render(
        request,
        "goals/goal_detail.html",
        {"goal": goal, "progress": services.goal_progress(goal), "contributions": goal.contributions.all()},
    )


@login_required
@require_POST
def goal_toggle_archive(request, pk):
    goal = get_object_or_404(SavingsGoal.objects.for_user(request.user), pk=pk)
    goal.is_archived = not goal.is_archived
    goal.save()
    messages.success(request, "Goal archived." if goal.is_archived else "Goal restored.")
    return redirect("goals:detail", pk=goal.pk)


@login_required
@require_http_methods(["GET", "POST"])
def goal_delete(request, pk):
    goal = get_object_or_404(SavingsGoal.objects.for_user(request.user), pk=pk)
    if request.method == "POST":
        goal.delete()
        messages.success(request, "Goal and its contributions deleted.")
        return redirect("goals:list")
    return render(request, "goals/goal_confirm_delete.html", {"goal": goal, "count": goal.contributions.count()})


@login_required
@require_http_methods(["GET", "POST"])
def contribution_create(request, pk):
    goal = get_object_or_404(SavingsGoal.objects.for_user(request.user), pk=pk)
    if goal.is_archived:
        messages.error(request, "This goal is archived. Restore it before adding contributions.")
        return redirect("goals:detail", pk=goal.pk)
    form = ContributionForm(request.POST or None, goal=goal)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Contribution added.")
        return redirect("goals:detail", pk=goal.pk)
    return render(request, "goals/contribution_form.html", {"form": form, "goal": goal, "editing": False})


@login_required
@require_http_methods(["GET", "POST"])
def contribution_edit(request, pk):
    contribution = get_object_or_404(GoalContribution.objects.for_user(request.user).select_related("goal"), pk=pk)
    form = ContributionForm(request.POST or None, instance=contribution, goal=contribution.goal)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Contribution updated.")
        return redirect("goals:detail", pk=contribution.goal_id)
    return render(request, "goals/contribution_form.html", {"form": form, "goal": contribution.goal, "editing": True})


@login_required
@require_http_methods(["GET", "POST"])
def contribution_delete(request, pk):
    contribution = get_object_or_404(GoalContribution.objects.for_user(request.user).select_related("goal"), pk=pk)
    if request.method == "POST":
        goal_id = contribution.goal_id
        contribution.delete()
        messages.success(request, "Contribution deleted.")
        return redirect("goals:detail", pk=goal_id)
    return render(request, "goals/contribution_confirm_delete.html", {"contribution": contribution})
