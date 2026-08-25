"""
Order views with status transition actions.
"""

from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Order, OrderStatus
from .permissions import IsOrderCustomer, IsOrderParticipantOrAdmin, IsOrderProvider
from .serializers import OrderCreateSerializer, OrderDetailSerializer, OrderListSerializer


@extend_schema_view(
    list=extend_schema(tags=['Orders'], summary='List orders'),
    retrieve=extend_schema(tags=['Orders'], summary='Get order details'),
    create=extend_schema(tags=['Orders'], summary='Create order (Customer only)'),
)
class OrderViewSet(viewsets.ModelViewSet):
    """
    Order management with role-based access and status workflow.

    - Customer: create orders, view own orders, cancel pending orders.
    - Provider: view incoming orders, accept/reject/start/complete.
    - Admin: view all orders.
    """

    http_method_names = ['get', 'post', 'patch']
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Filter orders by role."""
        user = self.request.user
        base_qs = Order.objects.select_related(
            'customer', 'provider', 'provider__user', 'service',
        )

        # Guard for drf-spectacular schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Order.objects.none()

        if user.is_admin:
            return base_qs

        if user.is_provider and hasattr(user, 'provider_profile'):
            return base_qs.filter(provider=user.provider_profile)

        # Customer — own orders only
        return base_qs.filter(customer=user)

    def get_serializer_class(self):
        if self.action == 'list':
            return OrderListSerializer
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderDetailSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated()]
        if self.action == 'retrieve':
            return [IsAuthenticated(), IsOrderParticipantOrAdmin()]
        return [IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        """Only customers can create orders."""
        if not request.user.is_customer:
            raise PermissionDenied('Only customers can create orders.')

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()

        return Response(
            {
                'success': True,
                'message': 'Order created successfully.',
                'data': OrderDetailSerializer(order).data,
            },
            status=status.HTTP_201_CREATED,
        )

    def _transition_order(self, request, pk, new_status: str, allowed_role: str):
        """
        Helper to transition order status with role and state validation.

        Args:
            new_status: Target OrderStatus value.
            allowed_role: 'customer' or 'provider'.
        """
        order = self.get_object()
        user = request.user

        # Check permission
        if allowed_role == 'customer' and order.customer != user:
            raise PermissionDenied('Only the order customer can perform this action.')
        if allowed_role == 'provider':
            if not hasattr(user, 'provider_profile') or order.provider != user.provider_profile:
                raise PermissionDenied('Only the order provider can perform this action.')

        # Validate transition
        try:
            order.transition_status(new_status)
        except DjangoValidationError as e:
            raise ValidationError({'status': e.messages})

        return Response({
            'success': True,
            'message': f'Order status changed to {new_status}.',
            'data': OrderDetailSerializer(order).data,
        })

    @extend_schema(
        tags=['Orders'],
        summary='Cancel order (Customer)',
        description='Customer cancels their pending, accepted, or in-progress order.',
        responses={200: OrderDetailSerializer},
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def cancel(self, request, pk=None):
        return self._transition_order(request, pk, OrderStatus.CANCELLED, 'customer')

    @extend_schema(
        tags=['Orders'],
        summary='Accept order (Provider)',
        description='Provider accepts a pending order.',
        responses={200: OrderDetailSerializer},
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def accept(self, request, pk=None):
        return self._transition_order(request, pk, OrderStatus.ACCEPTED, 'provider')

    @extend_schema(
        tags=['Orders'],
        summary='Reject order (Provider)',
        description='Provider rejects a pending order.',
        responses={200: OrderDetailSerializer},
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def reject(self, request, pk=None):
        return self._transition_order(request, pk, OrderStatus.REJECTED, 'provider')

    @extend_schema(
        tags=['Orders'],
        summary='Start order (Provider)',
        description='Provider marks an accepted order as in progress.',
        responses={200: OrderDetailSerializer},
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def start(self, request, pk=None):
        return self._transition_order(request, pk, OrderStatus.IN_PROGRESS, 'provider')

    @extend_schema(
        tags=['Orders'],
        summary='Complete order (Provider)',
        description='Provider marks an in-progress order as completed.',
        responses={200: OrderDetailSerializer},
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def complete(self, request, pk=None):
        return self._transition_order(request, pk, OrderStatus.COMPLETED, 'provider')
