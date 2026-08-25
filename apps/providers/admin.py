"""
Django admin configuration for providers app.
"""

from django.contrib import admin

from .models import ProviderProfile


@admin.register(ProviderProfile)
class ProviderProfileAdmin(admin.ModelAdmin):
    """Admin for ProviderProfile model."""

    list_display = [
        'user', 'business_name', 'city', 'rating',
        'total_reviews', 'is_verified', 'created_at',
    ]
    list_filter = ['is_verified', 'city']
    search_fields = ['user__email', 'user__first_name', 'business_name', 'city']
    ordering = ['-rating']
    readonly_fields = ['rating', 'total_reviews', 'created_at', 'updated_at']
