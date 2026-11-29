from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from accounts.models import AuditEvent
from inventory.models import StockLevel

from .models import Adjustment, DocumentStatus, Entry, Exit, StockMovement


@transaction.atomic
def confirm_entry(entry: Entry, user) -> Entry:
    entry = Entry.objects.select_for_update().prefetch_related("lines__product").get(pk=entry.pk)
    if entry.status != DocumentStatus.DRAFT:
        raise ValidationError("Solo se pueden confirmar entradas en borrador.")
    lines = list(entry.lines.all())
    if not lines:
        raise ValidationError("La entrada debe contener al menos un producto.")

    for line in lines:
        line.full_clean()
        stock, _ = StockLevel.objects.select_for_update().get_or_create(
            product=line.product,
            location=entry.location,
            defaults={"quantity": Decimal("0.00")},
        )
        stock.quantity += line.quantity
        stock.save(update_fields=["quantity", "updated_at"])
        if line.unit_cost != line.product.cost:
            line.product.cost = line.unit_cost
            line.product.save(update_fields=["cost", "updated_at"])
        StockMovement.objects.create(
            product=line.product,
            location=entry.location,
            kind=StockMovement.Kind.ENTRY,
            quantity_delta=line.quantity,
            reference=entry.reference,
            user=user,
        )

    entry.status = DocumentStatus.CONFIRMED
    entry.confirmed_at = timezone.now()
    entry.save(update_fields=["status", "confirmed_at"])
    AuditEvent.objects.create(user=user, action="confirm_entry", resource="Entry", resource_id=str(entry.pk))
    return entry


@transaction.atomic
def confirm_exit(exit_document: Exit, user) -> Exit:
    exit_document = Exit.objects.select_for_update().prefetch_related("lines__product").get(pk=exit_document.pk)
    if exit_document.status != DocumentStatus.DRAFT:
        raise ValidationError("Solo se pueden confirmar salidas en borrador.")
    lines = list(exit_document.lines.all())
    if not lines:
        raise ValidationError("La salida debe contener al menos un producto.")

    locked_stocks = {}
    for line in lines:
        line.full_clean()
        try:
            stock = StockLevel.objects.select_for_update().get(product=line.product, location=exit_document.location)
        except StockLevel.DoesNotExist as exc:
            raise ValidationError(f"No existe inventario para {line.product.name}.") from exc
        if stock.quantity < line.quantity:
            raise ValidationError(f"Existencia insuficiente para {line.product.name}.")
        locked_stocks[line.pk] = stock

    for line in lines:
        stock = locked_stocks[line.pk]
        stock.quantity -= line.quantity
        stock.save(update_fields=["quantity", "updated_at"])
        StockMovement.objects.create(
            product=line.product,
            location=exit_document.location,
            kind=StockMovement.Kind.EXIT,
            quantity_delta=-line.quantity,
            reference=exit_document.reference,
            user=user,
        )

    exit_document.status = DocumentStatus.CONFIRMED
    exit_document.confirmed_at = timezone.now()
    exit_document.save(update_fields=["status", "confirmed_at"])
    AuditEvent.objects.create(user=user, action="confirm_exit", resource="Exit", resource_id=str(exit_document.pk))
    return exit_document


@transaction.atomic
def apply_adjustment(adjustment: Adjustment, user) -> Adjustment:
    adjustment.full_clean()
    stock, _ = StockLevel.objects.select_for_update().get_or_create(
        product=adjustment.product,
        location=adjustment.location,
        defaults={"quantity": Decimal("0.00")},
    )
    resulting_quantity = stock.quantity + adjustment.quantity_delta
    if resulting_quantity < 0:
        raise ValidationError("El ajuste no puede producir una existencia negativa.")
    adjustment.created_by = user
    adjustment.save()
    stock.quantity = resulting_quantity
    stock.save(update_fields=["quantity", "updated_at"])
    StockMovement.objects.create(
        product=adjustment.product,
        location=adjustment.location,
        kind=StockMovement.Kind.ADJUSTMENT,
        quantity_delta=adjustment.quantity_delta,
        reference=adjustment.reference,
        user=user,
    )
    AuditEvent.objects.create(user=user, action="apply_adjustment", resource="Adjustment", resource_id=str(adjustment.pk))
    return adjustment
