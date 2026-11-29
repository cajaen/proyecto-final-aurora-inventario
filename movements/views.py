from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import redirect, render

from accounts.models import UserProfile

from .forms import AdjustmentForm, EntryForm, EntryLineFormSet, ExitForm, ExitLineFormSet
from .models import Adjustment, Entry, Exit, StockMovement
from .services import apply_adjustment, confirm_entry, confirm_exit


def require_inventory_operator(user):
    if user.is_superuser:
        return
    try:
        role = user.inventory_profile.role
    except UserProfile.DoesNotExist as exc:
        raise PermissionDenied("El usuario no tiene un perfil de inventario.") from exc
    if role not in {UserProfile.Role.ADMIN, UserProfile.Role.MANAGER, UserProfile.Role.OPERATOR}:
        raise PermissionDenied("El rol actual dispone únicamente de consulta.")


def next_reference(prefix, model):
    return f"{prefix}-{date.today():%Y%m%d}-{model.objects.count() + 1:03d}"


@login_required
def movement_list(request):
    context = {
        "entries": Entry.objects.select_related("supplier", "location")[:8],
        "exits": Exit.objects.select_related("location")[:8],
        "movements": StockMovement.objects.select_related("product", "location", "user")[:12],
    }
    return render(request, "movements/movement_list.html", context)


@login_required
def entry_create(request):
    require_inventory_operator(request.user)
    initial = {"reference": next_reference("ENT", Entry), "document_date": date.today()}
    form = EntryForm(request.POST or None, initial=initial)
    formset = EntryLineFormSet(request.POST or None, prefix="lines")
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        entry = form.save(commit=False)
        entry.created_by = request.user
        entry.save()
        formset.instance = entry
        formset.save()
        if request.POST.get("action") == "confirm":
            try:
                confirm_entry(entry, request.user)
                messages.success(request, f"La entrada {entry.reference} fue confirmada.")
            except ValidationError as exc:
                messages.error(request, f"La entrada quedó en borrador: {exc.messages[0]}")
        else:
            messages.success(request, f"La entrada {entry.reference} quedó guardada como borrador.")
        return redirect("movements:movement_list")
    return render(request, "movements/entry_form.html", {"form": form, "formset": formset, "kind": "entry", "page_title": "Nueva entrada", "page_help": "Registra los productos recibidos desde un proveedor."})


@login_required
def exit_create(request):
    require_inventory_operator(request.user)
    initial = {"reference": next_reference("SAL", Exit), "document_date": date.today()}
    form = ExitForm(request.POST or None, initial=initial)
    formset = ExitLineFormSet(request.POST or None, prefix="lines")
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        exit_document = form.save(commit=False)
        exit_document.created_by = request.user
        exit_document.save()
        formset.instance = exit_document
        formset.save()
        if request.POST.get("action") == "confirm":
            try:
                confirm_exit(exit_document, request.user)
                messages.success(request, f"La salida {exit_document.reference} fue confirmada.")
            except ValidationError as exc:
                messages.error(request, f"La salida quedó en borrador: {exc.messages[0]}")
        else:
            messages.success(request, f"La salida {exit_document.reference} quedó guardada como borrador.")
        return redirect("movements:movement_list")
    return render(request, "movements/exit_form.html", {"form": form, "formset": formset, "kind": "exit", "page_title": "Nueva salida", "page_help": "Documenta un despacho, consumo, devolución o pérdida."})


@login_required
def adjustment_create(request):
    require_inventory_operator(request.user)
    form = AdjustmentForm(request.POST or None, initial={"reference": next_reference("AJU", Adjustment)})
    if request.method == "POST" and form.is_valid():
        try:
            apply_adjustment(form.save(commit=False), request.user)
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            messages.success(request, "El ajuste fue aplicado y registrado en el historial.")
            return redirect("movements:movement_list")
    return render(request, "movements/adjustment_form.html", {"form": form})

# Create your views here.
