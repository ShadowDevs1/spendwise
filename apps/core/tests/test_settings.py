"""Phase 4: project-level settings promised by the approved decisions."""
import zoneinfo
from datetime import datetime, timezone as dt_timezone
from unittest import mock

from django.conf import settings
from django.test import SimpleTestCase
from django.utils import timezone

from apps.core import dates


class SettingsTests(SimpleTestCase):
    def test_timezone_is_karachi(self):
        self.assertEqual(settings.TIME_ZONE, "Asia/Karachi")
        self.assertTrue(settings.USE_TZ)

    def test_default_and_supported_currencies(self):
        self.assertEqual(settings.DEFAULT_CURRENCY, "PKR")
        self.assertEqual(settings.SUPPORTED_CURRENCIES, ["PKR", "USD", "EUR", "GBP", "AED", "SAR"])

    def test_today_is_karachi_date_not_utc(self):
        # 20:00 UTC on 9 Dec is already 01:00 on 10 Dec in Karachi (UTC+5).
        fake_now = datetime(2026, 12, 9, 20, 0, tzinfo=dt_timezone.utc)
        with mock.patch.object(timezone, "now", return_value=fake_now):
            self.assertEqual(dates.today().isoformat(), "2026-12-10")

    def test_month_start_and_future_limit(self):
        import datetime as d
        self.assertEqual(dates.month_start(d.date(2026, 12, 25)), d.date(2026, 12, 1))
        with mock.patch.object(dates, "today", return_value=d.date(2026, 12, 10)):
            self.assertEqual(dates.latest_transaction_date(), d.date(2027, 1, 9))  # today + 30
