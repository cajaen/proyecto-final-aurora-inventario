from .models import UserProfile


def permission_flags(request):
    user = request.user
    if not user.is_authenticated:
        return {}
    if user.is_superuser:
        return {"can_admin_users": True, "can_manage_inventory": True, "can_operate_inventory": True}
    profile = getattr(user, "inventory_profile", None)
    role = profile.role if profile else None
    return {
        "can_admin_users": role == UserProfile.Role.ADMIN,
        "can_manage_inventory": role in {UserProfile.Role.ADMIN, UserProfile.Role.MANAGER},
        "can_operate_inventory": role in {
            UserProfile.Role.ADMIN, UserProfile.Role.MANAGER, UserProfile.Role.OPERATOR
        },
    }
