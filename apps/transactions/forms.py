from django import forms

from apps.core import dates
from apps.core.money import MIN_AMOUNT

from .defaults import COLOR_CHOICES
from .models import KIND_CHOICES, PAYMENT_CHOICES, Category, Transaction, clean_name

INPUT = "w-full rounded-md border border-sw-control bg-sw-surface px-3 py-2 text-sw-ink min-h-11"


class CategorySelect(forms.Select):
    """A <select> whose options carry data-kind so the page can show only matching categories."""

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        instance = getattr(value, "instance", None)
        if instance is not None:
            option["attrs"]["data-kind"] = instance.kind
        return option


class CategoryForm(forms.ModelForm):
    color = forms.ChoiceField(choices=[(c, c) for c in COLOR_CHOICES], widget=forms.RadioSelect)

    class Meta:
        model = Category
        fields = ["name", "kind", "color"]
        widgets = {
            "name": forms.TextInput(attrs={"class": INPUT, "maxlength": 60}),
            "kind": forms.Select(attrs={"class": INPUT}),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.instance.user = user
        if self.instance.pk:
            self.fields["kind"].disabled = True  # D21: kind never changes
            self.fields["kind"].help_text = "The type cannot be changed after creation."
        elif not self.initial.get("color"):
            self.initial["color"] = COLOR_CHOICES[0]

    def clean(self):
        cleaned = super().clean()
        name = clean_name(cleaned.get("name", ""))
        kind = self.instance.kind if self.instance.pk else cleaned.get("kind")
        if name and kind:
            dup = Category.objects.filter(user=self.user, kind=kind, name__iexact=name)
            if self.instance.pk:
                dup = dup.exclude(pk=self.instance.pk)
            if dup.exists():
                self.add_error("name", f"You already have a {kind} category called “{name}”.")
        cleaned["name"] = name
        return cleaned


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ["kind", "amount", "date", "category", "description", "payment_method", "source"]
        widgets = {
            "kind": forms.RadioSelect(choices=KIND_CHOICES),
            "amount": forms.NumberInput(attrs={"class": INPUT, "step": "0.01", "min": str(MIN_AMOUNT), "inputmode": "decimal"}),
            "date": forms.DateInput(attrs={"class": INPUT, "type": "date"}, format="%Y-%m-%d"),
            "category": CategorySelect(attrs={"class": INPUT}),
            "description": forms.TextInput(attrs={"class": INPUT, "maxlength": 200}),
            "payment_method": forms.Select(attrs={"class": INPUT}, choices=PAYMENT_CHOICES),
            "source": forms.TextInput(attrs={"class": INPUT, "maxlength": 100}),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.instance.user = user
        self.fields["category"].queryset = Category.objects.for_user(user).order_by("kind", "name")
        self.fields["category"].empty_label = "Choose a category"
        self.fields["source"].label = "Income source (optional)"
        if not self.instance.pk:
            self.initial.setdefault("date", dates.today())
            self.initial.setdefault("kind", "expense")

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("kind") == "expense":
            cleaned["source"] = ""
        return cleaned


class TransactionFilterForm(forms.Form):
    q = forms.CharField(required=False, max_length=100)
    kind = forms.ChoiceField(required=False, choices=[("", "All types")] + KIND_CHOICES)
    category = forms.ModelChoiceField(required=False, queryset=Category.objects.none(), empty_label="All categories")
    date_from = forms.DateField(required=False)
    date_to = forms.DateField(required=False)
    status = forms.ChoiceField(
        required=False,
        choices=[("", "All"), ("counted", "Counted"), ("upcoming", "Upcoming")],
    )

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = Category.objects.for_user(user).order_by("kind", "name")
        for name in ("kind", "category", "status"):
            self.fields[name].widget.attrs["class"] = INPUT
