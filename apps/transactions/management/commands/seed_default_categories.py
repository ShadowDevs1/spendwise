from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.transactions.services import seed_default_categories


class Command(BaseCommand):
    help = "Create the default categories for every user that lacks them (safe to run repeatedly)."

    def handle(self, *args, **options):
        total = 0
        for user in get_user_model().objects.all():
            total += seed_default_categories(user)
        self.stdout.write(self.style.SUCCESS(f"Created {total} categories."))
