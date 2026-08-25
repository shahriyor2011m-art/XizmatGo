"""
Order serializers.
"""

from rest_framework import serializers

from apps.services.models import Service

from .models import Order, OrderStatus


class OrderListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for order listings."""

    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    provider_name = serializers.SerializerMethodField()
    service_title = serializers.CharField(source='service.title', read_only=True, default='')

    class Meta:
        model = Order
        fields = [
            'id', 'customer', 'customer_name', 'provider', 'provider_name',
            'service', 'service_title', 'price', 'status',
            'scheduled_date', 'scheduled_time', 'created_at',
        ]

    def get_provider_name(self, obj) -> str:
        return obj.provider.business_name or obj.provider.user.full_name


class OrderDetailSerializer(serializers.ModelSerializer):
    """Full order details."""

    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_email = serializers.EmailField(source='customer.email', read_only=True)
    provider_name = serializers.SerializerMethodField()
    service_title = serializers.CharField(source='service.title', read_only=True, default='')

    class Meta:
        model = Order
        fields = [
            'id', 'customer', 'customer_name', 'customer_email',
            'provider', 'provider_name', 'service', 'service_title',
            'description', 'scheduled_date', 'scheduled_time',
            'address', 'price', 'status', 'created_at', 'updated_at',
        ]

    def get_provider_name(self, obj) -> str:
        return obj.provider.business_name or obj.provider.user.full_name


class OrderCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for customers to create orders.

    Automatically sets customer, provider, and price from the selected service.
    """

    class Meta:
        model = Order
        fields = [
            'id', 'service', 'description', 'scheduled_date',
            'scheduled_time', 'address',
        ]
        read_only_fields = ['id']

    def validate_service(self, value: Service) -> Service:
        """Ensure the service is active."""
        if not value.is_active:
            raise serializers.ValidationError('This service is not currently available.')
        return value

    def validate(self, attrs: dict) -> dict:
        """Ensure the customer is not ordering their own service."""
        user = self.context['request'].user
        service = attrs['service']

        if hasattr(user, 'provider_profile') and service.provider == user.provider_profile:
            raise serializers.ValidationError({
                'service': 'You cannot order your own service.',
            })

        return attrs

    def create(self, validated_data: dict) -> Order:
        """Set customer, provider, and price from the service."""
        user = self.context['request'].user
        service = validated_data['service']

        validated_data['customer'] = user
        validated_data['provider'] = service.provider
        validated_data['price'] = service.price

        return super().create(validated_data)
