from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from accounts.models import AuditEvent
from inventory.models import Lot, LotStock, Product, StockLevel

from .models import Adjustment, DocumentStatus, Entry, Exit, ExitAllocation, StockMovement


def _legacy_lot_stock(product, location):
    """Representa existencias anteriores a la gestión por lotes sin duplicarlas."""
    rows = LotStock.objects.select_for_update().filter(lot__product=product, location=location)
    if rows.exists():
        return
    aggregate = StockLevel.objects.select_for_update().filter(product=product, location=location).first()
    if not aggregate or aggregate.quantity <= 0:
        return
    lot, _ = Lot.objects.get_or_create(
        product=product,
        code=f"INICIAL-{product.sku}",
        defaults={"received_at": date.today(), "notes": "Existencia inicial migrada al control por lotes."},
    )
    LotStock.objects.get_or_create(lot=lot, location=location, defaults={"quantity": aggregate.quantity})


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
        if line.product.shelf_life_type != Product.ShelfLifeType.NONE:
            if not line.lot_code or not line.expiration_date:
                raise ValidationError(
                    f"{line.product.name} requiere lote y fecha de vencimiento para su recepción."
                )
        lot_code = line.lot_code.strip() or f"SIN-LOTE-{entry.reference}-{line.product.sku}"
        lot = Lot.objects.select_for_update().filter(product=line.product, code=lot_code).first()
        expected_status = (
            Lot.ControlStatus.QUARANTINE
            if line.received_condition == line.ReceivedCondition.QUARANTINE
            else Lot.ControlStatus.AVAILABLE
        )
        if lot:
            if lot.expiration_date != line.expiration_date:
                raise ValidationError(f"El lote {lot_code} ya existe con otra fecha de vencimiento.")
        else:
            lot = Lot(
                product=line.product,
                supplier=entry.supplier,
                code=lot_code,
                production_date=line.production_date,
                expiration_date=line.expiration_date,
                received_at=entry.document_date,
                control_status=expected_status,
            )
            lot.full_clean()
            lot.save()
        lot_stock, _ = LotStock.objects.select_for_update().get_or_create(
            lot=lot, location=entry.location, defaults={"quantity": Decimal("0.00")}
        )
        lot_stock.quantity += line.quantity
        lot_stock.save(update_fields=["quantity", "updated_at"])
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
            lot=lot,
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

    plans = {}
    for line in lines:
        line.full_clean()
        _legacy_lot_stock(line.product, exit_document.location)
        try:
            stock = StockLevel.objects.select_for_update().get(product=line.product, location=exit_document.location)
        except StockLevel.DoesNotExist as exc:
            raise ValidationError(f"No existe inventario para {line.product.name}.") from exc
        if stock.quantity < line.quantity:
            raise ValidationError(f"Existencia insuficiente para {line.product.name}.")
        minimum_date = date.today() + timedelta(days=line.product.min_dispatch_days)
        candidates = list(
            LotStock.objects.select_for_update()
            .select_related("lot")
            .filter(
                lot__product=line.product,
                lot__control_status=Lot.ControlStatus.AVAILABLE,
                location=exit_document.location,
                quantity__gt=0,
            )
        )
        candidates = [
            row for row in candidates
            if row.lot.expiration_date is None or row.lot.expiration_date >= minimum_date
        ]
        candidates.sort(
            key=lambda row: (
                row.lot.expiration_date is None,
                row.lot.expiration_date or date.max,
                row.lot.received_at,
                row.pk,
            )
        )
        remaining = line.quantity
        allocations = []
        for lot_stock in candidates:
            assigned = min(remaining, lot_stock.quantity)
            if assigned > 0:
                allocations.append((lot_stock, assigned))
                remaining -= assigned
            if remaining == 0:
                break
        if remaining > 0:
            raise ValidationError(
                f"No hay existencia despachable suficiente para {line.product.name}; revise vencimientos o cuarentenas."
            )
        plans[line.pk] = (stock, allocations)

    for line in lines:
        stock, allocations = plans[line.pk]
        stock.quantity -= line.quantity
        stock.save(update_fields=["quantity", "updated_at"])
        for lot_stock, assigned in allocations:
            lot_stock.quantity -= assigned
            lot_stock.save(update_fields=["quantity", "updated_at"])
            ExitAllocation.objects.create(line=line, lot=lot_stock.lot, quantity=assigned)
            StockMovement.objects.create(
                product=line.product,
                location=exit_document.location,
                lot=lot_stock.lot,
                kind=StockMovement.Kind.EXIT,
                quantity_delta=-assigned,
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
    lot = adjustment.lot
    if lot and lot.product_id != adjustment.product_id:
        raise ValidationError("El lote seleccionado no pertenece al producto.")
    if lot is None:
        lot, _ = Lot.objects.get_or_create(
            product=adjustment.product,
            code=f"AJUSTE-{adjustment.product.sku}",
            defaults={"received_at": date.today(), "notes": "Lote técnico para ajustes sin lote indicado."},
        )
        adjustment.lot = lot
    lot_stock, _ = LotStock.objects.select_for_update().get_or_create(
        lot=lot, location=adjustment.location, defaults={"quantity": Decimal("0.00")}
    )
    stock, _ = StockLevel.objects.select_for_update().get_or_create(
        product=adjustment.product,
        location=adjustment.location,
        defaults={"quantity": Decimal("0.00")},
    )
    resulting_quantity = stock.quantity + adjustment.quantity_delta
    if resulting_quantity < 0:
        raise ValidationError("El ajuste no puede producir una existencia negativa.")
    resulting_lot_quantity = lot_stock.quantity + adjustment.quantity_delta
    if resulting_lot_quantity < 0:
        raise ValidationError("El ajuste no puede dejar el lote con existencia negativa.")
    adjustment.created_by = user
    adjustment.save()
    stock.quantity = resulting_quantity
    stock.save(update_fields=["quantity", "updated_at"])
    lot_stock.quantity = resulting_lot_quantity
    lot_stock.save(update_fields=["quantity", "updated_at"])
    StockMovement.objects.create(
        product=adjustment.product,
        location=adjustment.location,
        lot=lot,
        kind=StockMovement.Kind.ADJUSTMENT,
        quantity_delta=adjustment.quantity_delta,
        reference=adjustment.reference,
        user=user,
    )
    AuditEvent.objects.create(user=user, action="apply_adjustment", resource="Adjustment", resource_id=str(adjustment.pk))
    return adjustment
