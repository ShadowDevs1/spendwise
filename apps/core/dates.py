"""Date helpers. Never call date.today(); always use these (Asia/Karachi, D19, T1, T3).

Tests can freeze "today" by patching `apps.core.dates.today`.
"""
import datetime

from django.utils import timezone

EARLIEST_DATE = datetime.date(2000, 1, 1)  # T3
MAX_FUTURE_DAYS = 30  # D12


def today() -> datetime.date:
    """The current date in the project timezone (Asia/Karachi)."""
    return timezone.localdate()


def month_start(value: datetime.date) -> datetime.date:
    """First day of the month containing `value`."""
    return value.replace(day=1)


def latest_transaction_date() -> datetime.date:
    """Furthest future date a transaction may have (today + 30 days)."""
    return today() + datetime.timedelta(days=MAX_FUTURE_DAYS)


def next_month_start(value: datetime.date) -> datetime.date:
    """First day of the month AFTER the one containing `value`."""
    first = month_start(value)
    return (first.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)


def add_months(value: datetime.date, months: int) -> datetime.date:
    """First day of the month `months` away from `value` (negative = earlier)."""
    index = value.year * 12 + (value.month - 1) + months
    return datetime.date(index // 12, index % 12 + 1, 1)


def parse_month(text, default=None) -> datetime.date:
    """Parse 'YYYY-MM' into the first day of that month; bad input gives `default` (or this month)."""
    try:
        year, month = str(text).split("-")
        parsed = datetime.date(int(year), int(month), 1)
        if parsed >= EARLIEST_DATE.replace(day=1):
            return parsed
    except (ValueError, TypeError, AttributeError):
        pass
    return default if default is not None else month_start(today())
