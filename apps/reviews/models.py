"""
Review model — customer reviews for completed orders.
"""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.orders.models import Order
from apps.providers.models import ProviderProfile


class Review(models.Model):
    """
    Customer review for a completed order.

    One review per order, rating from 1-5.
    """

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews',
        help_text='Customer who wrote the review.',
    )
    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name='reviews',
        help_text='Provider being reviewed.',
    )
    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name='review',
        help_text='Completed order this review is for.',
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='Rating from 1 (worst) to 5 (best).',
    )
    comment = models.TextField(
        blank=True,
        default='',
        help_text='Optional review text.',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'
        ordering = ['-created_at']
        # Extra safety: one review per customer per order
        constraints = [
            models.UniqueConstraint(
                fields=['customer', 'order'],
                name='unique_review_per_order',
            ),
        ]

    def __str__(self) -> str:
        return f'Review by {self.customer.full_name} — {self.rating}/5'
