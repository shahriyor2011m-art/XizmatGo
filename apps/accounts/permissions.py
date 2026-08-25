"""
Custom permission classes for role-based authorization.
"""

from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Allow access only to admin users."""

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_admin
        )


class IsProvider(BasePermission):
    """Allow access only to provider users."""

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_provider
        )


class IsCustomer(BasePermission):
    """Allow access only to customer users."""

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_customer
        )


class IsOwnerOrAdmin(BasePermission):
    """Allow access to the object owner or admin users."""

    def has_object_permission(self, request, view, obj) -> bool:
        if request.user.is_admin:
            return True
        # Check common owner field names
        if hasattr(obj, 'user'):
            return obj.user == request.user
        return obj == request.user


class IsProviderOrAdmin(BasePermission):
    """Allow access to provider or admin users."""

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_provider or request.user.is_admin)
        )
