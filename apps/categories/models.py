"""
Category model for service classification.
"""

from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    """
    Service category for organizing provider services.

    Examples: IT xizmatlari, Ta'mirlash, Ta'lim, Go'zallik, etc.
    """

    name = models.CharField(
        max_length=100,
        unique=True,
        help_text='Category name.',
    )
    slug = models.SlugField(
        max_length=120,
        unique=True,
        db_index=True,
        help_text='URL-friendly identifier (auto-generated from name).',
    )
    description = models.TextField(
        blank=True,
        default='',
        help_text='Category description.',
    )
    icon = models.CharField(
        max_length=100,
        blank=True,
        default='',
        help_text='Icon name or CSS class for the category.',
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text='Only active categories are visible to customers.',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        """Auto-generate slug from name if not provided."""
        if not self.slug:
            self.slug = slugify(self.name)
            # Ensure uniqueness
            original_slug = self.slug
            counter = 1
            while Category.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f'{original_slug}-{counter}'
                counter += 1
        super().save(*args, **kwargs)
