"""
Auto-create ProviderProfile when a user with PROVIDER role is created.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.accounts.models import User, UserRole

from .models import ProviderProfile


@receiver(post_save, sender=User)
def create_provider_profile(sender, instance: User, created: bool, **kwargs):
    """
    Automatically create a ProviderProfile for users with PROVIDER role.
    """
    if created and instance.role == UserRole.PROVIDER:
        ProviderProfile.objects.get_or_create(user=instance)
