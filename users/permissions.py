# users/permissions.py
from rest_framework.permissions import BasePermission

class IsNotDelivery(BasePermission):
    """
    تمنع شركة التوصيل من الوصول إلى الواجهات التي لا تخصها
    """
    def has_permission(self, request, view):
        return request.user.account_type != 'delivery'
