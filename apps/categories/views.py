"""
Category views.
"""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.accounts.permissions import IsAdmin

from .models import Category
from .serializers import (
    CategoryCreateUpdateSerializer,
    CategoryDetailSerializer,
    CategoryListSerializer,
)


@extend_schema_view(
    list=extend_schema(tags=['Categories'], summary='List categories'),
    retrieve=extend_schema(tags=['Categories'], summary='Get category details'),
    create=extend_schema(tags=['Categories'], summary='Create category (Admin only)'),
    partial_update=extend_schema(tags=['Categories'], summary='Update category (Admin only)'),
    destroy=extend_schema(tags=['Categories'], summary='Delete category (Admin only)'),
)
class CategoryViewSet(viewsets.ModelViewSet):
    """
    Category management.

    - Public: list and retrieve active categories.
    - Admin: full CRUD (create, update, delete, view inactive).
    """

    lookup_field = 'pk'
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAuthenticated(), IsAdmin()]

    def get_queryset(self):
        """
        Public users see only active categories.
        Admin users see all categories.
        """
        if (
            self.request.user.is_authenticated
            and self.request.user.is_admin
        ):
            return Category.objects.all()
        return Category.objects.filter(is_active=True)

    def get_serializer_class(self):
        if self.action == 'list':
            return CategoryListSerializer
        if self.action in ['create', 'partial_update']:
            return CategoryCreateUpdateSerializer
        return CategoryDetailSerializer
