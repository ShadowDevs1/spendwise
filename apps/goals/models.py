"""SavingsGoal and GoalContribution (DATABASE_DESIGN.md). Contributions are NOT transactions (D11)."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from apps.core import dates
from apps.core.models import TimeStampedModel
from apps.core.money import MAX_AMOUNT, MIN_AMOUNT


class SavingsGoalQuerySet(models.QuerySet):
    def for_user(self, user):
        return self.filter(user=user)


class SavingsGoal(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="savings_goals")
    name = models.CharField(max_length=100)
    target_amount = models.DecimalField(max_digits=12, decimal_places=2)
    deadline = models.DateField(null=True, blank=True)
    is_archived = models.BooleanField(default=False)

    objects = SavingsGoalQuerySet.as_manager()

    class Meta:
        ordering = ["is_archived", "name"]
        indexes = [models.Index(fields=["user", "is_archived"], name="goal_user_archived")]
        constraints = [
            models.CheckConstraint(condition=Q(target_amount__gt=0), name="goal_target_positive"),
        ]

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        self.name = " ".join((self.name or "").split())
        errors = {}
        if not self.name:
            errors["name"] = "Name cannot be blank."
        if self.target_amount is not None and not (MIN_AMOUNT <= self.target_amount <= MAX_AMOUNT):
            errors["target_amount"] = "Target must be between 0.01 and 99,999,999.99."
        if errors:
            raise ValidationError(errors)


class ContributionQuerySet(models.QuerySet):
    def for_user(self, user):
        # D25: a contribution has no user column; its owner is goal.user.
        return self.filter(goal__user=user)


class GoalContribution(TimeStampedModel):
    goal = models.ForeignKey(SavingsGoal, on_delete=models.CASCADE, related_name="contributions")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()

    objects = ContributionQuerySet.as_manager()

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [models.Index(fields=["goal", "date"], name="contrib_goal_date")]
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="contribution_amount_positive"),
        ]

    def __str__(self):
        return f"{self.amount} to {self.goal} on {self.date}"

    @property
    def user(self):
        return self.goal.user

    def clean(self):
        super().clean()
        errors = {}
        if self.amount is not None and not (MIN_AMOUNT <= self.amount <= MAX_AMOUNT):
            errors["amount"] = "Amount must be between 0.01 and 99,999,999.99."
        if self.date is not None and not (dates.EARLIEST_DATE <= self.date <= dates.today()):
            errors["date"] = "Contribution dates cannot be in the future."
        if self.goal_id and self.goal.is_archived and self._state.adding:
            errors["__all__"] = "This goal is archived. Restore it before adding contributions."
        if errors:
            raise ValidationError(errors)
