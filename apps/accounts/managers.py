from django.contrib.auth.base_user import BaseUserManager
from django.db import transaction


def normalize_email(email) -> str:
    """Trim spaces and lowercase the WHOLE address (D22).

    Django's built-in normalize_email only lowercases the part after '@'; SpendWise
    lowercases everything so "Ali@Mail.com" and "ali@mail.com" are the same account.
    """
    return (email or "").strip().lower()


class UserManager(BaseUserManager):
    """Creates users that log in with an email address instead of a username (T5)."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        email = normalize_email(email)
        if not email:
            raise ValueError("An email address is required.")
        # One database transaction: the user and the Profile are saved together or not
        # at all (T6). User.save() also does this itself, so every path is covered.
        with transaction.atomic():
            user = self.model(email=email, **extra_fields)
            user.set_password(password)
            user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self._create_user(email, password, **extra_fields)
