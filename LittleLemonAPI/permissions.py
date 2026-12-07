from rest_framework.permissions import BasePermission

class IsManager(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_autheticated and request.user.groups.filter(name='Manager').exists()
        )