"""Budget, as approved in docs/DATABASE_DESIGN.md. Spent / percentage / status are calculated, never stored."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from apps.core import dates
from apps.core.models import TimeStampedModel
from apps.core.money import MAX_AMOUNT, MIN_AMOUNT


class BudgetQuerySet(models.QuerySet):
    def for_user(self, user):
        return self.filter(user=user)


class Budget(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="budgets")
    month = models.DateField()
    # NULL category = the overall monthly budget (D14: independent of category budgets).
    category = models.ForeignKey(
        "transactions.Category", null=True, blank=True, on_delete=models.CASCADE, related_name="budgets"
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    objects = BudgetQuerySet.as_manager()

    class Meta:
        ordering = ["-month", "id"]
        constraints = [
            models.CheckConstraint(condition=Q(month__day=1), name="budget_month_is_first_day"),
            models.CheckConstraint(condition=Q(amount__gt=0), name="budget_amount_positive"),
            models.UniqueConstraint(
                fields=["user", "month", "category"],
                condition=Q(category__isnull=False),
                name="uniq_budget_user_month_category",
            ),
            models.UniqueConstraint(
                fields=["user", "month"],
                condition=Q(category__isnull=True),
                name="uniq_budget_overall_user_month",
            ),
        ]

    def __str__(self):
        target = self.category.name if self.category_id else "Overall"
        return f"{target} budget {self.month:%Y-%m}"

    @property
    def is_overall(self) -> bool:
        return self.category_id is None

    def clean(self):
        super().clean()
        errors = {}
        if self.month is not None:
            self.month = self.month.replace(day=1)
            latest = dates.add_months(dates.today(), 12)
            if not (dates.EARLIEST_DATE <= self.month <= latest):
                errors["month"] = "Choose a month between January 2000 and 12 months from now."
        if self.category_id:
            if self.category.user_id != self.user_id:
                errors["category"] = "Choose one of your own categories."
            elif self.category.kind != "expense":
                errors["category"] = "Budgets can only be set for expense categories."
        if self.amount is not None and not (MIN_AMOUNT <= self.amount <= MAX_AMOUNT):
            errors["amount"] = "Amount must be between 0.01 and 99,999,999.99."
        if self.month is not None and not errors:
            dup = Budget.objects.filter(user=self.user, month=self.month, category=self.category)
            if self.pk:
                dup = dup.exclude(pk=self.pk)
            if dup.exists():
                errors["__all__"] = "A budget for this month and category already exists. Edit it instead."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if self.month:
            self.month = self.month.replace(day=1)
        super().save(*args, **kwargs)
