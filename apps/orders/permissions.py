"""
Order permissions — object-level access control.
"""

from rest_framework.permissions import BasePermission


class IsOrderCustomer(BasePermission):
    """Allow access only to the order's customer."""

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.customer == request.user


class IsOrderProvider(BasePermission):
    """Allow access only to the order's provider."""

    def has_object_permission(self, request, view, obj) -> bool:
        if not hasattr(request.user, 'provider_profile'):
            return False
        return obj.provider == request.user.provider_profile


class IsOrderParticipantOrAdmin(BasePermission):
    """Allow access to the order's customer, provider, or admin."""

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user

        if user.is_admin:
            return True

        if obj.customer == user:
            return True

        if hasattr(user, 'provider_profile') and obj.provider == user.provider_profile:
            return True

        return False
