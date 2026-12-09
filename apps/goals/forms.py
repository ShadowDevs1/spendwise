from django import forms

from apps.core import dates
from apps.core.money import MIN_AMOUNT
from apps.transactions.forms import INPUT

from .models import GoalContribution, SavingsGoal


class GoalForm(forms.ModelForm):
    class Meta:
        model = SavingsGoal
        fields = ["name", "target_amount", "deadline"]
        widgets = {
            "name": forms.TextInput(attrs={"class": INPUT, "maxlength": 100}),
            "target_amount": forms.NumberInput(attrs={"class": INPUT, "step": "0.01", "min": str(MIN_AMOUNT), "inputmode": "decimal"}),
            "deadline": forms.DateInput(attrs={"class": INPUT, "type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.user = user
        self.fields["deadline"].label = "Deadline (optional)"
        self.fields["target_amount"].label = "Target amount"

    def clean_deadline(self):
        deadline = self.cleaned_data.get("deadline")
        # T13: a deadline must be today or later when it is set or changed.
        if deadline and "deadline" in self.changed_data and deadline < dates.today():
            raise forms.ValidationError("The deadline cannot be in the past.")
        return deadline


class ContributionForm(forms.ModelForm):
    class Meta:
        model = GoalContribution
        fields = ["amount", "date"]
        widgets = {
            "amount": forms.NumberInput(attrs={"class": INPUT, "step": "0.01", "min": str(MIN_AMOUNT), "inputmode": "decimal"}),
            "date": forms.DateInput(attrs={"class": INPUT, "type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, goal, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.goal = goal
        if not self.instance.pk:
            self.initial.setdefault("date", dates.today())
