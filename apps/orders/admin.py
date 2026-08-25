"""
Django admin configuration for orders app.
"""

from django.contrib import admin

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin for Order model."""

    list_display = [
        'id', 'customer', 'provider', 'service',
        'price', 'status', 'scheduled_date', 'created_at',
    ]
    list_filter = ['status', 'created_at']
    search_fields = [
        'customer__email', 'customer__first_name',
        'provider__user__email', 'service__title',
    ]
    ordering = ['-created_at']
    raw_id_fields = ['customer', 'provider', 'service']
    readonly_fields = ['created_at', 'updated_at']
