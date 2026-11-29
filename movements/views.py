from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import AuditEvent
from accounts.permissions import require_manager, require_operator

from .forms import AdjustmentForm, EntryForm, EntryLineFormSet, ExitForm, ExitLineFormSet, RecipientForm
from .models import Adjustment, DocumentStatus, Entry, Exit, Recipient, StockMovement
from .services import apply_adjustment, confirm_entry, confirm_exit


def next_reference(prefix, model):
    return f"{prefix}-{date.today():%Y%m%d}-{model.objects.count() + 1:03d}"


@login_required
def movement_list(request):
    context = {
        "entries": Entry.objects.select_related("supplier", "location")[:8],
        "exits": Exit.objects.select_related("location", "recipient")[:8],
        "movements": StockMovement.objects.select_related("product", "location", "lot", "user")[:12],
    }
    return render(request, "movements/movement_list.html", context)


@login_required
def entry_create(request):
    require_operator(request.user)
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
        return redirect("movements:entry_detail", pk=entry.pk)
    return render(request, "movements/entry_form.html", {"form": form, "formset": formset, "kind": "entry", "page_title": "Recepción de mercancía", "page_help": "Nueva entrada de mercancía: registra cantidades, lotes y vigencia de lo recibido."})


@login_required
def exit_create(request):
    require_operator(request.user)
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
        return redirect("movements:exit_detail", pk=exit_document.pk)
    return render(request, "movements/exit_form.html", {"form": form, "formset": formset, "kind": "exit", "page_title": "Nueva salida", "page_help": "Documenta un despacho, consumo, devolución o pérdida."})


@login_required
def adjustment_create(request):
    require_operator(request.user)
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


@login_required
def entry_detail(request, pk):
    entry = get_object_or_404(
        Entry.objects.select_related("supplier", "location", "created_by").prefetch_related("lines__product"), pk=pk
    )
    return render(request, "movements/entry_detail.html", {"entry": entry})


@login_required
def exit_detail(request, pk):
    exit_document = get_object_or_404(
        Exit.objects.select_related("recipient", "location", "created_by").prefetch_related(
            "lines__product", "lines__allocations__lot"
        ), pk=pk,
    )
    return render(request, "movements/exit_detail.html", {"exit_document": exit_document})


@login_required
@require_POST
def entry_confirm(request, pk):
    require_operator(request.user)
    entry = get_object_or_404(Entry, pk=pk)
    try:
        confirm_entry(entry, request.user)
        messages.success(request, f"La recepción {entry.reference} fue confirmada.")
    except ValidationError as exc:
        messages.error(request, exc.messages[0])
    return redirect("movements:entry_detail", pk=pk)


@login_required
@require_POST
def exit_confirm(request, pk):
    require_operator(request.user)
    exit_document = get_object_or_404(Exit, pk=pk)
    try:
        confirm_exit(exit_document, request.user)
        messages.success(request, f"El despacho {exit_document.reference} fue confirmado.")
    except ValidationError as exc:
        messages.error(request, exc.messages[0])
    return redirect("movements:exit_detail", pk=pk)


def _cancel_draft(document, user):
    if document.status != DocumentStatus.DRAFT:
        raise ValidationError("Solo se pueden anular documentos en borrador.")
    document.status = DocumentStatus.CANCELLED
    document.save(update_fields=["status"])
    AuditEvent.objects.create(
        user=user, action="cancel_draft", resource=document.__class__.__name__, resource_id=str(document.pk)
    )


@login_required
@require_POST
def entry_cancel(request, pk):
    require_operator(request.user)
    entry = get_object_or_404(Entry, pk=pk)
    try:
        _cancel_draft(entry, request.user)
        messages.success(request, f"La recepción {entry.reference} fue anulada.")
    except ValidationError as exc:
        messages.error(request, exc.messages[0])
    return redirect("movements:entry_detail", pk=pk)


@login_required
@require_POST
def exit_cancel(request, pk):
    require_operator(request.user)
    exit_document = get_object_or_404(Exit, pk=pk)
    try:
        _cancel_draft(exit_document, request.user)
        messages.success(request, f"El despacho {exit_document.reference} fue anulado.")
    except ValidationError as exc:
        messages.error(request, exc.messages[0])
    return redirect("movements:exit_detail", pk=pk)


@login_required
def recipient_list(request):
    query = request.GET.get("q", "").strip()
    recipients = Recipient.objects.annotate(dispatch_count=Count("exits"))
    if query:
        recipients = recipients.filter(
            Q(name__icontains=query) | Q(identification__icontains=query) | Q(contact__icontains=query)
        )
    return render(request, "movements/recipient_list.html", {"recipients": recipients, "query": query})


@login_required
def recipient_detail(request, pk):
    recipient = get_object_or_404(
        Recipient.objects.prefetch_related("exits__location", "exits__lines"), pk=pk
    )
    return render(request, "movements/recipient_detail.html", {"recipient": recipient})


def _recipient_form_view(request, recipient=None):
    require_manager(request.user)
    form = RecipientForm(request.POST or None, instance=recipient)
    if request.method == "POST" and form.is_valid():
        is_new = recipient is None
        recipient = form.save()
        AuditEvent.objects.create(
            user=request.user,
            action="create_recipient" if is_new else "update_recipient",
            resource="Recipient",
            resource_id=str(recipient.pk),
        )
        messages.success(request, f"Los datos de {recipient.name} fueron guardados.")
        return redirect("movements:recipient_detail", pk=recipient.pk)
    return render(request, "movements/recipient_form.html", {"form": form, "recipient": recipient})


@login_required
def recipient_create(request):
    return _recipient_form_view(request)


@login_required
def recipient_update(request, pk):
    return _recipient_form_view(request, get_object_or_404(Recipient, pk=pk))
