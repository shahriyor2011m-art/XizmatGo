"""
Serializers for services.
"""

from rest_framework import serializers

from apps.categories.serializers import CategoryListSerializer
from apps.providers.serializers import ProviderListSerializer

from .models import Service


class ServiceListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for service listings."""

    provider_name = serializers.CharField(
        source='provider.business_name', read_only=True,
    )
    provider_rating = serializers.DecimalField(
        source='provider.rating', max_digits=3, decimal_places=2, read_only=True,
    )
    category_name = serializers.CharField(
        source='category.name', read_only=True,
    )

    class Meta:
        model = Service
        fields = [
            'id', 'title', 'price', 'price_type', 'location',
            'provider', 'provider_name', 'provider_rating',
            'category', 'category_name', 'is_active', 'created_at',
        ]


class ServiceDetailSerializer(serializers.ModelSerializer):
    """Full service details with nested provider and category."""

    provider = ProviderListSerializer(read_only=True)
    category = CategoryListSerializer(read_only=True)

    class Meta:
        model = Service
        fields = [
            'id', 'provider', 'category', 'title', 'description',
            'price', 'price_type', 'location', 'is_active',
            'created_at', 'updated_at',
        ]


class ServiceCreateSerializer(serializers.ModelSerializer):
    """Serializer for providers to create services."""

    class Meta:
        model = Service
        fields = [
            'id', 'category', 'title', 'description',
            'price', 'price_type', 'location', 'is_active',
        ]
        read_only_fields = ['id']

    def validate_category(self, value):
        """Ensure the category is active."""
        if not value.is_active:
            raise serializers.ValidationError('Cannot assign an inactive category.')
        return value

    def create(self, validated_data):
        """Set the provider from the current user."""
        user = self.context['request'].user
        validated_data['provider'] = user.provider_profile
        return super().create(validated_data)


class ServiceUpdateSerializer(serializers.ModelSerializer):
    """Serializer for providers to update their services."""

    class Meta:
        model = Service
        fields = [
            'category', 'title', 'description',
            'price', 'price_type', 'location', 'is_active',
        ]

    def validate_category(self, value):
        """Ensure the category is active."""
        if not value.is_active:
            raise serializers.ValidationError('Cannot assign an inactive category.')
        return value
