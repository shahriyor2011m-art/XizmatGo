"""
Service model — provider-offered services.
"""

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from apps.categories.models import Category
from apps.providers.models import ProviderProfile


class PriceType(models.TextChoices):
    """Price type choices for services."""
    FIXED = 'FIXED', 'Fixed Price'
    FROM = 'FROM', 'Starting From'
    NEGOTIABLE = 'NEGOTIABLE', 'Negotiable'


class Service(models.Model):
    """
    A service offered by a provider.

    Examples: "Kompyuter Windows o'rnatish", "Matematika repetitorligi", etc.
    """

    provider = models.ForeignKey(
        ProviderProfile,
        on_delete=models.CASCADE,
        related_name='services',
        help_text='Provider offering this service.',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='services',
        help_text='Service category.',
    )
    title = models.CharField(
        max_length=200,
        db_index=True,
        help_text='Service title.',
    )
    description = models.TextField(
        blank=True,
        default='',
        help_text='Detailed description of the service.',
    )
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))],
        help_text='Service price in UZS.',
    )
    price_type = models.CharField(
        max_length=12,
        choices=PriceType.choices,
        default=PriceType.FIXED,
    )
    location = models.CharField(
        max_length=200,
        blank=True,
        default='',
        help_text='Service location or area.',
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text='Only active services are visible and orderable.',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Service'
        verbose_name_plural = 'Services'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['provider', 'is_active']),
            models.Index(fields=['price']),
        ]

    def __str__(self) -> str:
        return f'{self.title} — {self.provider.business_name or self.provider.user.full_name}'
