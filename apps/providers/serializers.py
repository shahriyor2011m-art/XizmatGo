"""
Serializers for provider profiles.
"""

from rest_framework import serializers

from apps.accounts.serializers import UserSerializer

from .models import ProviderProfile


class ProviderListSerializer(serializers.ModelSerializer):
    """Lightweight provider listing."""

    user = UserSerializer(read_only=True)

    class Meta:
        model = ProviderProfile
        fields = [
            'id', 'user', 'business_name', 'city',
            'experience_years', 'rating', 'total_reviews',
            'is_verified', 'avatar',
        ]


class ProviderDetailSerializer(serializers.ModelSerializer):
    """Full provider profile details."""

    user = UserSerializer(read_only=True)

    class Meta:
        model = ProviderProfile
        fields = [
            'id', 'user', 'business_name', 'bio', 'address',
            'city', 'phone', 'experience_years', 'avatar',
            'rating', 'total_reviews', 'is_verified',
            'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'user', 'rating', 'total_reviews',
            'is_verified', 'created_at', 'updated_at',
        ]


class ProviderUpdateSerializer(serializers.ModelSerializer):
    """Serializer for providers to update their own profile."""

    class Meta:
        model = ProviderProfile
        fields = [
            'business_name', 'bio', 'address', 'city',
            'phone', 'experience_years', 'avatar',
        ]
