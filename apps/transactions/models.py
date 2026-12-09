"""Category and Transaction, as approved in docs/DATABASE_DESIGN.md."""
import re

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower

from apps.core import dates
from apps.core.models import TimeStampedModel
from apps.core.money import MAX_AMOUNT, MIN_AMOUNT

KIND_INCOME, KIND_EXPENSE = "income", "expense"
KIND_CHOICES = [(KIND_INCOME, "Income"), (KIND_EXPENSE, "Expense")]

PAYMENT_CHOICES = [
    ("cash", "Cash"),
    ("card", "Card"),
    ("bank_transfer", "Bank transfer"),
    ("mobile_wallet", "Mobile wallet"),
    ("other", "Other"),
]

hex_color_validator = RegexValidator(r"^#[0-9A-Fa-f]{6}$", "Enter a colour like #1E40AF.")


def clean_name(value: str) -> str:
    """Trim and collapse inner spaces."""
    return re.sub(r"\s+", " ", (value or "").strip())


class CategoryQuerySet(models.QuerySet):
    def for_user(self, user):
        return self.filter(user=user)


class Category(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="categories")
    name = models.CharField(max_length=60)
    kind = models.CharField(max_length=7, choices=KIND_CHOICES)
    color = models.CharField(max_length=7, default="#64748B", validators=[hex_color_validator])
    icon = models.CharField(max_length=30, default="tag")

    objects = CategoryQuerySet.as_manager()

    class Meta:
        ordering = ["kind", "name"]
        verbose_name_plural = "categories"
        constraints = [
            models.UniqueConstraint(Lower("name"), "user", "kind", name="uniq_category_user_kind_name_ci"),
            models.CheckConstraint(
                condition=Q(kind__in=["income", "expense"]), name="category_kind_valid"
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.kind})"

    def clean(self):
        super().clean()
        self.name = clean_name(self.name)
        if not self.name:
            raise ValidationError({"name": "Name cannot be blank."})

    def save(self, *args, **kwargs):
        self.name = clean_name(self.name)
        # D21: the kind of an existing category never changes.
        if self.pk:
            old_kind = Category.objects.filter(pk=self.pk).values_list("kind", flat=True).first()
            if old_kind is not None and old_kind != self.kind:
                raise ValueError("A category's kind cannot be changed.")
        super().save(*args, **kwargs)


class TransactionQuerySet(models.QuerySet):
    def for_user(self, user):
        return self.filter(user=user)

    def counted(self):
        """Only rows dated today or earlier count in totals (T1)."""
        return self.filter(date__lte=dates.today())

    def upcoming(self):
        return self.filter(date__gt=dates.today())


class Transaction(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="transactions")
    kind = models.CharField(max_length=7, choices=KIND_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    description = models.CharField(max_length=200, blank=True)
    category = models.ForeignKey(Category, on_delete=models.RESTRICT, related_name="transactions")
    payment_method = models.CharField(max_length=14, choices=PAYMENT_CHOICES, default="cash")
    source = models.CharField(max_length=100, blank=True)

    objects = TransactionQuerySet.as_manager()

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [
            models.Index(fields=["user", "date"], name="txn_user_date"),
            models.Index(fields=["user", "kind", "date"], name="txn_user_kind_date"),
            models.Index(fields=["user", "category", "date"], name="txn_user_cat_date"),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="txn_amount_positive"),
            models.CheckConstraint(condition=Q(kind__in=["income", "expense"]), name="txn_kind_valid"),
            models.CheckConstraint(
                condition=Q(kind="income") | Q(source=""), name="source_only_for_income"
            ),
        ]

    def __str__(self):
        return f"{self.kind} {self.amount} on {self.date}"

    @property
    def is_upcoming(self) -> bool:
        return self.date > dates.today()

    def clean(self):
        super().clean()
        errors = {}
        if self.category_id:
            if self.category.user_id != self.user_id:
                errors["category"] = "Choose one of your own categories."
            elif self.category.kind != self.kind:
                errors["category"] = "The category type must match the transaction type."
        if self.amount is not None and not (MIN_AMOUNT <= self.amount <= MAX_AMOUNT):
            errors["amount"] = "Amount must be between 0.01 and 99,999,999.99."
        if self.date is not None and not (dates.EARLIEST_DATE <= self.date <= dates.latest_transaction_date()):
            errors["date"] = "Date must be between 2000-01-01 and 30 days from today."
        if self.kind != KIND_INCOME and self.source:
            self.source = ""
        if errors:
            raise ValidationError(errors)
