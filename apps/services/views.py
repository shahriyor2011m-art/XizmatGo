"""
Service views with filtering, search, and provider-only CRUD.
"""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.accounts.permissions import IsProvider, IsProviderOrAdmin

from .filters import ServiceFilter
from .models import Service
from .serializers import (
    ServiceCreateSerializer,
    ServiceDetailSerializer,
    ServiceListSerializer,
    ServiceUpdateSerializer,
)


@extend_schema_view(
    list=extend_schema(
        tags=['Services'],
        summary='List services',
        description='Public endpoint. Supports filtering, search, and ordering.',
    ),
    retrieve=extend_schema(tags=['Services'], summary='Get service details'),
    create=extend_schema(tags=['Services'], summary='Create service (Provider only)'),
    partial_update=extend_schema(tags=['Services'], summary='Update service (Owner Provider only)'),
    destroy=extend_schema(tags=['Services'], summary='Delete service (Owner Provider only)'),
)
class ServiceViewSet(viewsets.ModelViewSet):
    """
    Service management.

    - Public: list and retrieve active services with filtering and search.
    - Provider: CRUD on own services only.
    """

    filterset_class = ServiceFilter
    search_fields = ['title', 'description']
    ordering_fields = ['price', 'created_at', 'provider__rating']
    ordering = ['-created_at']
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        if self.action == 'create':
            return [IsAuthenticated(), IsProvider()]
        return [IsAuthenticated(), IsProviderOrAdmin()]

    def get_queryset(self):
        """
        Public users see only active services.
        Providers see their own services (including inactive).
        Admins see all.
        """
        base_qs = Service.objects.select_related(
            'provider', 'provider__user', 'category',
        )

        user = self.request.user

        if not user.is_authenticated:
            return base_qs.filter(is_active=True)

        if user.is_admin:
            return base_qs

        if user.is_provider and self.action in ['list']:
            # Providers see public active services (to browse)
            return base_qs.filter(is_active=True)

        if user.is_provider:
            # For detail/update/delete, allow access to own services
            return base_qs.filter(provider=user.provider_profile)

        return base_qs.filter(is_active=True)

    def get_serializer_class(self):
        if self.action == 'list':
            return ServiceListSerializer
        if self.action == 'create':
            return ServiceCreateSerializer
        if self.action == 'partial_update':
            return ServiceUpdateSerializer
        return ServiceDetailSerializer

    def perform_update(self, serializer):
        """Ensure providers can only update their own services."""
        service = self.get_object()
        user = self.request.user
        if user.is_provider and service.provider != user.provider_profile:
            raise PermissionDenied('You can only update your own services.')
        serializer.save()

    def perform_destroy(self, instance):
        """Ensure providers can only delete their own services."""
        user = self.request.user
        if user.is_provider and instance.provider != user.provider_profile:
            raise PermissionDenied('You can only delete your own services.')
        instance.delete()
