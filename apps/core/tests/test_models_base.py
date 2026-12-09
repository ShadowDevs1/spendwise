"""TimeStampedModel (T19) is abstract and provides both timestamps."""
from django.db import models
from django.test import SimpleTestCase

from apps.core.models import TimeStampedModel


class TimeStampedModelTests(SimpleTestCase):
    def test_is_abstract_with_both_fields(self):
        self.assertTrue(TimeStampedModel._meta.abstract)
        fields = {f.name for f in TimeStampedModel._meta.get_fields()}
        self.assertEqual(fields, {"created_at", "updated_at"})
