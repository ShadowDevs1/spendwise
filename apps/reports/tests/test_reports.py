import csv
import datetime
import io

from django.test import TestCase
from django.urls import reverse

from apps.core.testing import cat, frozen_today, make_txn, make_user

D = datetime.date


class ReportTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.force_login(self.user)
        make_txn(self.user, "income", "1000.00", D(2026, 12, 1), cat(self.user, "Allowance", "income"))
        make_txn(self.user, "expense", "300.00", D(2026, 12, 2), cat(self.user, "Food"), "Groceries")
        make_txn(self.user, "expense", "100.00", D(2026, 12, 3), cat(self.user, "Books"))
        make_txn(self.user, "expense", "55.00", D(2026, 11, 3), cat(self.user, "Books"))

    def test_requires_sign_in(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("reports:summary")).status_code, 302)
        self.assertEqual(self.client.get(reverse("reports:export_csv")).status_code, 302)

    def test_summary_numbers(self):
        with frozen_today():
            response = self.client.get(reverse("reports:summary"), {"month": "2026-12"})
        t = response.context["totals"]
        self.assertEqual((str(t["income"]), str(t["expense"]), str(t["net"])), ("1000.00", "400.00", "600.00"))
        self.assertEqual([c["name"] for c in response.context["categories"]], ["Food", "Books"])
        self.assertEqual([c["share"] for c in response.context["categories"]], [75, 25])
        self.assertContains(response, "Rs 600.00")

    def test_empty_month_message(self):
        with frozen_today():
            response = self.client.get(reverse("reports:summary"), {"month": "2026-01"})
        self.assertContains(response, "nothing to summarise")

    def test_csv_export_of_month(self):
        with frozen_today():
            response = self.client.get(reverse("reports:export_csv"), {"month": "2026-12"})
        self.assertEqual(response["Content-Type"], "text/csv; charset=utf-8")
        self.assertIn("spendwise-transactions-2026-12.csv", response["Content-Disposition"])
        rows = list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))
        self.assertEqual(rows[0][:5], ["Date", "Type", "Category", "Description", "Amount"])
        self.assertEqual(len(rows), 4)  # header + 3 December rows
        self.assertIn(["2026-12-02", "expense", "Food", "Groceries", "300.00", "PKR", "Cash", "", "counted"], rows)

    def test_csv_export_all(self):
        with frozen_today():
            response = self.client.get(reverse("reports:export_csv"), {"month": "all"})
        self.assertEqual(len(list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))), 5)

    def test_csv_never_contains_other_users_rows(self):
        other = make_user("other@example.com")
        make_txn(other, "expense", "9999.00", D(2026, 12, 2), description="SECRET")
        with frozen_today():
            response = self.client.get(reverse("reports:export_csv"), {"month": "all"})
        self.assertNotIn("SECRET", response.content.decode("utf-8-sig"))

    def test_csv_blocks_formula_injection(self):
        make_txn(self.user, "expense", "1.00", D(2026, 12, 4), description="=HYPERLINK(\"http://x\")")
        with frozen_today():
            response = self.client.get(reverse("reports:export_csv"), {"month": "2026-12"})
        self.assertIn("'=HYPERLINK", response.content.decode("utf-8-sig"))
