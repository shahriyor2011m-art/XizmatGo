"""
Provider profile model.
"""

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class ProviderProfile(models.Model):
    """
    Extended profile for Provider users.

    Contains business information, rating, and verification status.
    Auto-created when a user registers with PROVIDER role.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='provider_profile',
    )
    business_name = models.CharField(
        max_length=200,
        blank=True,
        default='',
        help_text='Business or professional name.',
    )
    bio = models.TextField(
        blank=True,
        default='',
        help_text='Short biography or description of services.',
    )
    address = models.CharField(
        max_length=300,
        blank=True,
        default='',
    )
    city = models.CharField(
        max_length=100,
        blank=True,
        default='',
        db_index=True,
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        default='',
    )
    experience_years = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text='Years of professional experience.',
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        help_text='Profile picture.',
    )
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        help_text='Average rating from reviews (1-5).',
    )
    total_reviews = models.PositiveIntegerField(
        default=0,
        help_text='Total number of reviews received.',
    )
    is_verified = models.BooleanField(
        default=False,
        help_text='Whether this provider has been verified by admin.',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Provider Profile'
        verbose_name_plural = 'Provider Profiles'
        ordering = ['-rating']

    def __str__(self) -> str:
        name = self.business_name or self.user.full_name
        return f'{name} (Rating: {self.rating})'
