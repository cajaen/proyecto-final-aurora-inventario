from django.core.exceptions import PermissionDenied

from .models import UserProfile


def require_roles(user, *allowed_roles):
    if user.is_superuser:
        return
    try:
        role = user.inventory_profile.role
    except UserProfile.DoesNotExist as exc:
        raise PermissionDenied("El usuario no tiene un perfil de inventario.") from exc
    if role not in allowed_roles:
        raise PermissionDenied("El rol actual no permite realizar esta operación.")


def require_operator(user):
    require_roles(user, UserProfile.Role.ADMIN, UserProfile.Role.MANAGER, UserProfile.Role.OPERATOR)


def require_manager(user):
    require_roles(user, UserProfile.Role.ADMIN, UserProfile.Role.MANAGER)


def require_admin(user):
    require_roles(user, UserProfile.Role.ADMIN)
