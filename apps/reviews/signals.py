"""
Signals to auto-update provider rating when reviews change.
"""

from django.db.models import Avg
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Review


def _update_provider_rating(provider):
    """Recalculate provider's average rating and total reviews."""
    reviews = Review.objects.filter(provider=provider)
    total = reviews.count()
    avg = reviews.aggregate(avg_rating=Avg('rating'))['avg_rating'] or 0.00

    provider.rating = round(avg, 2)
    provider.total_reviews = total
    provider.save(update_fields=['rating', 'total_reviews'])


@receiver(post_save, sender=Review)
def update_rating_on_save(sender, instance, **kwargs):
    """Update provider rating when a review is created or updated."""
    _update_provider_rating(instance.provider)


@receiver(post_delete, sender=Review)
def update_rating_on_delete(sender, instance, **kwargs):
    """Update provider rating when a review is deleted."""
    _update_provider_rating(instance.provider)
