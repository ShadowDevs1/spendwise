from django.contrib import admin

from .models import GoalContribution, SavingsGoal


class ContributionInline(admin.TabularInline):
    model = GoalContribution
    extra = 0


@admin.register(SavingsGoal)
class SavingsGoalAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "target_amount", "deadline", "is_archived")
    inlines = [ContributionInline]
    search_fields = ("name", "user__email")
