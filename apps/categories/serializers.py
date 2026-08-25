"""
Serializers for categories.
"""

from rest_framework import serializers

from .models import Category


class CategoryListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for category listings."""

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'icon', 'is_active']


class CategoryDetailSerializer(serializers.ModelSerializer):
    """Full category details."""

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'icon', 'is_active', 'created_at']
        read_only_fields = ['id', 'slug', 'created_at']


class CategoryCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for admin category CRUD operations."""

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'icon', 'is_active']
        read_only_fields = ['id']
        extra_kwargs = {
            'slug': {'required': False},
        }
