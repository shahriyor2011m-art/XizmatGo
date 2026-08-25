"""
Django admin configuration for reviews app.
"""

from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin for Review model."""

    list_display = ['id', 'customer', 'provider', 'order', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['customer__email', 'provider__user__email', 'comment']
    ordering = ['-created_at']
    raw_id_fields = ['customer', 'provider', 'order']
    readonly_fields = ['created_at', 'updated_at']
