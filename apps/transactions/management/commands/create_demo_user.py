"""Create (or reuse) a demo user so the app can be shown right away. Never touches other users."""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.transactions.services import seed_default_categories


class Command(BaseCommand):
    help = "Create the demo user demo@spendwise.test (staff, so it can use the sign-in form until Phase 5B)."

    def add_arguments(self, parser):
        parser.add_argument("--email", default="demo@spendwise.test")
        parser.add_argument("--password", default="SpendWiseDemo2026!")

    def handle(self, *args, **opts):
        User = get_user_model()
        user = User.objects.filter(email=opts["email"].lower()).first()
        if user is None:
            user = User.objects.create_user(opts["email"], opts["password"], is_staff=True, first_name="Demo")
            self.stdout.write(self.style.SUCCESS(f"Created {user.email}"))
        else:
            self.stdout.write(f"{user.email} already exists; password left unchanged.")
        seed_default_categories(user)
        self.stdout.write("Sign in at http://127.0.0.1:8000/admin/login/ with this email.")
