"""Phase 4 proof of the Budget.month CHECK (D23) on the database in use.

The real Budget model arrives in Phase 8. To prove the constraint now, this test builds a
throw-away model with the SAME constraint text as DATABASE_DESIGN.md, creates its table
with Django's schema editor, and tries to insert valid and invalid months.
Run against SQLite now; run again against PostgreSQL in Phase 10 (and re-check in Phase 8).
"""
import datetime

from django.db import IntegrityError, connection, models, transaction
from django.test import TransactionTestCase
from django.test.utils import isolate_apps


class BudgetMonthCheckTests(TransactionTestCase):
    @isolate_apps("apps.core")
    def test_month_must_be_first_day(self):
        class ProbeBudget(models.Model):
            month = models.DateField()
            amount = models.DecimalField(max_digits=12, decimal_places=2)

            class Meta:
                app_label = "core"
                constraints = [
                    models.CheckConstraint(
                        condition=models.Q(month__day=1), name="budget_month_is_first_day"
                    ),
                    models.CheckConstraint(
                        condition=models.Q(amount__gt=0), name="probe_amount_positive"
                    ),
                ]

        with connection.schema_editor() as editor:
            editor.create_model(ProbeBudget)
        try:
            # Valid: first day of the month
            ProbeBudget.objects.create(month=datetime.date(2026, 12, 1), amount="100.00")
            ProbeBudget.objects.create(month=datetime.date(2028, 2, 1), amount="1.00")

            # Invalid: any other day must be refused by the DATABASE
            for bad_day in (datetime.date(2026, 12, 2), datetime.date(2026, 12, 31), datetime.date(2028, 2, 29)):
                with self.subTest(day=bad_day), self.assertRaises(IntegrityError):
                    with transaction.atomic():
                        ProbeBudget.objects.create(month=bad_day, amount="100.00")

            # Invalid: amount 0 is refused too
            with self.assertRaises(IntegrityError):
                with transaction.atomic():
                    ProbeBudget.objects.create(month=datetime.date(2026, 11, 1), amount="0.00")
        finally:
            with connection.schema_editor() as editor:
                editor.delete_model(ProbeBudget)
