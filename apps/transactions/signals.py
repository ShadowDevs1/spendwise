from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=settings.AUTH_USER_MODEL, dispatch_uid="seed_default_categories")
def seed_categories_for_new_user(sender, instance, created, **kwargs):
    """Every new user gets the default categories in the same transaction as the user (T6)."""
    if created:
        from .services import seed_default_categories

        seed_default_categories(instance)
