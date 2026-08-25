"""
Review views with permission checks.
"""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import Review
from .serializers import (
    ReviewCreateSerializer,
    ReviewDetailSerializer,
    ReviewListSerializer,
    ReviewUpdateSerializer,
)


@extend_schema_view(
    list=extend_schema(tags=['Reviews'], summary='List reviews'),
    retrieve=extend_schema(tags=['Reviews'], summary='Get review details'),
    create=extend_schema(tags=['Reviews'], summary='Create review (Customer, completed order only)'),
    partial_update=extend_schema(tags=['Reviews'], summary='Update review (Owner only)'),
    destroy=extend_schema(tags=['Reviews'], summary='Delete review (Owner or Admin)'),
)
class ReviewViewSet(viewsets.ModelViewSet):
    """
    Review management.

    - Public: list and retrieve reviews.
    - Customer: create review for completed orders, update/delete own reviews.
    - Admin: manage all reviews.
    """

    http_method_names = ['get', 'post', 'patch', 'delete']
    filterset_fields = ['provider', 'customer', 'rating']
    ordering_fields = ['rating', 'created_at']
    ordering = ['-created_at']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        return Review.objects.select_related(
            'customer', 'provider', 'provider__user', 'order',
        )

    def get_serializer_class(self):
        if self.action == 'list':
            return ReviewListSerializer
        if self.action == 'create':
            return ReviewCreateSerializer
        if self.action == 'partial_update':
            return ReviewUpdateSerializer
        return ReviewDetailSerializer

    def perform_update(self, serializer):
        """Ensure only the review owner can update."""
        review = self.get_object()
        user = self.request.user
        if not user.is_admin and review.customer != user:
            raise PermissionDenied('You can only update your own reviews.')
        serializer.save()

    def perform_destroy(self, instance):
        """Ensure only the review owner or admin can delete."""
        user = self.request.user
        if not user.is_admin and instance.customer != user:
            raise PermissionDenied('You can only delete your own reviews.')
        instance.delete()
