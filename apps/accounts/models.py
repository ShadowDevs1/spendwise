"""accounts.User and accounts.Profile, exactly as approved in docs/DATABASE_DESIGN.md."""
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction
from django.db.models.functions import Lower

from .managers import UserManager, normalize_email

CURRENCY_LABELS = {
    "PKR": "PKR - Pakistani Rupee",
    "USD": "USD - US Dollar",
    "EUR": "EUR - Euro",
    "GBP": "GBP - British Pound",
    "AED": "AED - UAE Dirham",
    "SAR": "SAR - Saudi Riyal",
}
# Built from the one list in settings so the two can never disagree (D18, BR-13).
CURRENCY_CHOICES = [(code, CURRENCY_LABELS[code]) for code in settings.SUPPORTED_CURRENCIES]

THEME_LIGHT, THEME_DARK, THEME_SYSTEM = "light", "dark", "system"
THEME_CHOICES = [
    (THEME_LIGHT, "Light"),
    (THEME_DARK, "Dark"),
    (THEME_SYSTEM, "Use my device setting"),
]


class User(AbstractUser):
    """A SpendWise account. The email address is the only login identifier."""

    username = None  # removed on purpose (T5)
    email = models.EmailField("email address", max_length=254, unique=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        constraints = [
            # Second safety net next to unique=True: case-insensitive uniqueness in the database.
            models.UniqueConstraint(Lower("email"), name="uniq_user_email_ci"),
        ]

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        self.email = normalize_email(self.email)
        creating = self._state.adding
        # User and Profile are saved in ONE transaction (T6, D22): if the Profile cannot be
        # created, the user is rolled back too, so there is never a user without a Profile.
        with transaction.atomic(using=kwargs.get("using")):
            super().save(*args, **kwargs)
            if creating:
                Profile.objects.get_or_create(user=self)


class Profile(models.Model):
    """Per-user preferences. One row per user, created automatically with the user."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default="PKR")
    # Percent of a budget at which a warning is shown (BR-9). Default 80.
    alert_threshold = models.PositiveSmallIntegerField(
        default=80, validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    theme = models.CharField(max_length=6, choices=THEME_CHOICES, default=THEME_LIGHT)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(alert_threshold__gte=1) & models.Q(alert_threshold__lte=100),
                name="profile_alert_threshold_1_to_100",
            ),
        ]

    def __str__(self):
        return f"Profile of {self.user}"

    def can_change_currency(self) -> bool:
        """D27: currency is locked while the user has any financial record.

        Transactions, budgets, savings goals and contributions now exist, and
        `_has_financial_records()` looks for all four.
        """
        return not self._has_financial_records()

    def _has_financial_records(self) -> bool:
        """D27: any transaction, budget, savings goal (archived or not) or contribution locks currency."""
        from django.apps import apps

        user = self.user
        if apps.get_model("transactions", "Transaction").objects.filter(user=user).exists():
            return True
        if apps.get_model("budgets", "Budget").objects.filter(user=user).exists():
            return True
        if apps.get_model("goals", "SavingsGoal").objects.filter(user=user).exists():
            return True
        return apps.get_model("goals", "GoalContribution").objects.filter(goal__user=user).exists()

    def clean(self):
        super().clean()
        if self.pk:
            old = Profile.objects.filter(pk=self.pk).values_list("currency", flat=True).first()
            if old is not None and old != self.currency and not self.can_change_currency():
                raise ValidationError(
                    {"currency": "Currency cannot be changed while you have financial records."}
                )
