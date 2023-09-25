from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwnerOfObject(BasePermission):
    """
    Allow access only to your user account (but still allows to create new users)
    """

    def has_object_permission(self, request, view, obj):
        return obj == request.user


class IsStaffUser(BasePermission):
    """
    Allow access only to your user account (but still allows to create new users)
    """

    def has_permission(self, request, view):
        return request.user.is_staff

    def has_object_permission(self, request, view, obj):
        return request.user.is_staff


class IsAdminUser(BasePermission):
    """
    Allows access only to admin users.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_admin
