"""
Review serializers with order completion validation.
"""

from rest_framework import serializers

from apps.orders.models import OrderStatus

from .models import Review


class ReviewListSerializer(serializers.ModelSerializer):
    """Lightweight review listing."""

    customer_name = serializers.CharField(source='customer.full_name', read_only=True)

    class Meta:
        model = Review
        fields = [
            'id', 'customer', 'customer_name', 'provider',
            'order', 'rating', 'comment', 'created_at',
        ]


class ReviewDetailSerializer(serializers.ModelSerializer):
    """Full review details."""

    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_email = serializers.EmailField(source='customer.email', read_only=True)

    class Meta:
        model = Review
        fields = [
            'id', 'customer', 'customer_name', 'customer_email',
            'provider', 'order', 'rating', 'comment',
            'created_at', 'updated_at',
        ]


class ReviewCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for customers to create reviews.

    Validates:
    - Order must be COMPLETED
    - Order must belong to the customer
    - No duplicate reviews for the same order
    """

    class Meta:
        model = Review
        fields = ['id', 'order', 'rating', 'comment']
        read_only_fields = ['id']

    def validate_order(self, value):
        """Ensure order is completed and belongs to the customer."""
        user = self.context['request'].user

        if value.customer != user:
            raise serializers.ValidationError('You can only review your own orders.')

        if value.status != OrderStatus.COMPLETED:
            raise serializers.ValidationError(
                'You can only review completed orders.'
            )

        # Check for existing review
        if hasattr(value, 'review'):
            raise serializers.ValidationError(
                'A review already exists for this order.'
            )

        return value

    def create(self, validated_data):
        """Set customer and provider from the order."""
        user = self.context['request'].user
        order = validated_data['order']

        validated_data['customer'] = user
        validated_data['provider'] = order.provider

        return super().create(validated_data)


class ReviewUpdateSerializer(serializers.ModelSerializer):
    """Serializer for customers to update their review."""

    class Meta:
        model = Review
        fields = ['rating', 'comment']
