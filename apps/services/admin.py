"""
Django admin configuration for services app.
"""

from django.contrib import admin

from .models import Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    """Admin for Service model."""

    list_display = [
        'title', 'provider', 'category', 'price',
        'price_type', 'is_active', 'created_at',
    ]
    list_filter = ['category', 'price_type', 'is_active']
    search_fields = ['title', 'description', 'provider__user__email']
    ordering = ['-created_at']
    raw_id_fields = ['provider', 'category']
