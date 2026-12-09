from django.db import models


class TimeStampedModel(models.Model):
    """Abstract base: created_at / updated_at on every model that needs them (T19, D26).

    Change rows with save(), not QuerySet.update(), or updated_at is not refreshed.
    """

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
