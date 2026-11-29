from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .forms import InventoryUserCreationForm, InventoryUserUpdateForm
from .models import AuditEvent
from .permissions import require_admin


@login_required
def user_list(request):
    require_admin(request.user)
    users = User.objects.select_related("inventory_profile").order_by("username")
    return render(request, "accounts/user_list.html", {"users": users})


@login_required
def user_create(request):
    require_admin(request.user)
    form = InventoryUserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        AuditEvent.objects.create(user=request.user, action="create_user", resource="User", resource_id=str(user.pk))
        messages.success(request, f"El usuario {user.username} fue creado correctamente.")
        return redirect("accounts:user_list")
    return render(request, "accounts/user_form.html", {"form": form})


@login_required
def user_update(request, pk):
    require_admin(request.user)
    account = get_object_or_404(User.objects.select_related("inventory_profile"), pk=pk)
    form = InventoryUserUpdateForm(request.POST or None, instance=account)
    if request.method == "POST" and form.is_valid():
        if account == request.user and not form.cleaned_data["is_active"]:
            form.add_error("is_active", "No puede desactivar la cuenta con la que inició sesión.")
        else:
            account = form.save()
            AuditEvent.objects.create(
                user=request.user,
                action="update_user",
                resource="User",
                resource_id=str(account.pk),
                detail={"role": form.cleaned_data["role"], "active": account.is_active},
            )
            messages.success(request, f"El perfil de {account.username} fue actualizado.")
            return redirect("accounts:user_list")
    return render(request, "accounts/user_form.html", {"form": form, "account": account})
