from typing import Optional
from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied, NotAuthenticated
from .models import AccessRule, BusinessElement

class IsAuthenticatedCustom(BasePermission):
    def has_permission(self, request, view):
        if getattr(request, "user", None) is None:
            raise NotAuthenticated("Unauthorized")
        return True

class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        u = getattr(request, "user", None)
        return bool(u and u.role and u.role.code == "admin")

def get_rule(user, element_code: str) -> Optional[AccessRule]:
    if not user or not user.is_active or not getattr(user, "role", None):
        return None
    try:
        element = BusinessElement.objects.get(code=element_code)
    except BusinessElement.DoesNotExist:
        return None
    return AccessRule.objects.filter(role=user.role, element=element).first()

def has_access(user, element_code: str, action: str, owner_id=None) -> bool:
    rule = get_rule(user, element_code)
    if not rule:
        return False

    if action == "read":
        if rule.can_read_all:
            return True
        return rule.can_read and (owner_id is not None and int(owner_id) == int(user.id))

    if action == "create":
        return rule.can_create

    if action == "update":
        if rule.can_update_all:
            return True
        return rule.can_update and (owner_id is not None and int(owner_id) == int(user.id))

    if action == "delete":
        if rule.can_delete_all:
            return True
        return rule.can_delete and (owner_id is not None and int(owner_id) == int(user.id))

    return False

def AccessPermissionFactory(element_code: str, action: str, owner_field: Optional[str] = None):
    class _AccessPermission(BasePermission):
        message = "Forbidden"

        def has_permission(self, request, view):
            user = getattr(request, "user", None)
            if owner_field:
                return True
            if not has_access(user, element_code, action, owner_id=(user.id if user else None)):
                raise PermissionDenied("Forbidden")
            return True

        def has_object_permission(self, request, view, obj):
            user = getattr(request, "user", None)
            owner_id = None
            if owner_field:
                if isinstance(obj, dict):
                    owner_id = obj.get(owner_field)
                else:
                    owner_id = getattr(obj, owner_field, None)
            if not has_access(user, element_code, action, owner_id=owner_id):
                raise PermissionDenied("Forbidden")
            return True

    return _AccessPermission
