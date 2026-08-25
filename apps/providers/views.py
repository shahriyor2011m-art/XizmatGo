"""
Provider views.
"""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.accounts.permissions import IsProvider

from .models import ProviderProfile
from .serializers import (
    ProviderDetailSerializer,
    ProviderListSerializer,
    ProviderUpdateSerializer,
)


@extend_schema_view(
    list=extend_schema(tags=['Providers'], summary='List all providers'),
    retrieve=extend_schema(tags=['Providers'], summary='Get provider details'),
)
class ProviderViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Public provider listing and detail views.

    Anyone can view provider profiles.
    """

    permission_classes = [AllowAny]
    queryset = ProviderProfile.objects.select_related('user').filter(
        user__is_active=True,
    )

    def get_serializer_class(self):
        if self.action == 'list':
            return ProviderListSerializer
        return ProviderDetailSerializer


@extend_schema_view(
    get=extend_schema(tags=['Providers'], summary='Get my provider profile'),
    patch=extend_schema(tags=['Providers'], summary='Update my provider profile'),
)
class ProviderMeView(generics.RetrieveUpdateAPIView):
    """
    Get or update the current provider's profile.

    Only accessible to users with PROVIDER role.
    """

    permission_classes = [IsAuthenticated, IsProvider]
    http_method_names = ['get', 'patch']

    def get_object(self):
        profile, _ = ProviderProfile.objects.get_or_create(user=self.request.user)
        return profile

    def get_serializer_class(self):
        if self.request.method == 'PATCH':
            return ProviderUpdateSerializer
        return ProviderDetailSerializer

    def update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return super().update(request, *args, **kwargs)
