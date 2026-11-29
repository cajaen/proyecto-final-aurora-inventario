from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

from .forms import InventoryUserCreationForm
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

# Create your views here.
