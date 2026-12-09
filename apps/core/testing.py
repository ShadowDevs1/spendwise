"""Small helpers shared by the test suites."""
import datetime
from contextlib import contextmanager
from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model

from apps.transactions.models import Category, Transaction

FROZEN_TODAY = datetime.date(2026, 12, 15)
PASSWORD = "pw-123456-xyz"


def make_user(email="ali@example.com"):
    return get_user_model().objects.create_user(email, PASSWORD)


def cat(user, name, kind="expense"):
    """A default category of the user (created automatically with the user)."""
    return Category.objects.get(user=user, name=name, kind=kind)


def make_txn(user, kind, amount, date, category=None, description="", source=""):
    category = category or cat(user, "Other", kind)
    return Transaction.objects.create(
        user=user, kind=kind, amount=Decimal(str(amount)), date=date, category=category,
        description=description, source=source if kind == "income" else "",
    )


@contextmanager
def frozen_today(value=FROZEN_TODAY):
    with mock.patch("apps.core.dates.today", return_value=value):
        yield
