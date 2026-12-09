import datetime

from django import forms

from apps.core import dates
from apps.core.money import MIN_AMOUNT
from apps.transactions.forms import INPUT
from apps.transactions.models import Category

from .models import Budget


class BudgetForm(forms.ModelForm):
    month = forms.CharField(
        label="Month",
        widget=forms.DateInput(format="%Y-%m", attrs={"type": "month", "class": INPUT}),
    )

    class Meta:
        model = Budget
        fields = ["month", "category", "amount"]
        widgets = {
            "category": forms.Select(attrs={"class": INPUT}),
            "amount": forms.NumberInput(attrs={"class": INPUT, "step": "0.01", "min": str(MIN_AMOUNT), "inputmode": "decimal"}),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.instance.user = user
        self.fields["category"].queryset = Category.objects.for_user(user).filter(kind="expense").order_by("name")
        self.fields["category"].empty_label = "Overall monthly budget (all expenses)"
        self.fields["category"].required = False
        self.fields["category"].label = "Applies to"
        self.fields["amount"].label = "Budget amount"
        if self.instance.pk:
            # Month and category identify the budget; to change them, create a new one.
            self.fields["month"].disabled = True
            self.fields["category"].disabled = True
            self.initial["month"] = self.instance.month.strftime("%Y-%m")
        else:
            self.initial.setdefault("month", dates.month_start(dates.today()).strftime("%Y-%m"))

    def clean_month(self):
        raw = str(self.cleaned_data["month"]).strip()[:7]
        try:
            year, month = raw.split("-")
            return datetime.date(int(year), int(month), 1)
        except (ValueError, TypeError):
            raise forms.ValidationError("Enter a month like 2026-12.")
