"""
Django filter for services.
"""

import django_filters

from .models import Service


class ServiceFilter(django_filters.FilterSet):
    """Filter for service listings."""

    category = django_filters.NumberFilter(field_name='category__id')
    category_slug = django_filters.CharFilter(field_name='category__slug')
    provider = django_filters.NumberFilter(field_name='provider__id')
    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    price_type = django_filters.CharFilter(field_name='price_type')
    location = django_filters.CharFilter(field_name='location', lookup_expr='icontains')
    city = django_filters.CharFilter(field_name='provider__city', lookup_expr='icontains')

    class Meta:
        model = Service
        fields = [
            'category', 'category_slug', 'provider',
            'min_price', 'max_price', 'price_type',
            'location', 'city',
        ]
