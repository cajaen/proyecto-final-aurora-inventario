from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from inventory.models import Lot, Product, StockLocation
from suppliers.models import Supplier


class DocumentStatus(models.TextChoices):
    DRAFT = "draft", "Borrador"
    CONFIRMED = "confirmed", "Confirmado"
    CANCELLED = "cancelled", "Anulado"


class Entry(models.Model):
    reference = models.CharField("referencia", max_length=50, unique=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="entries")
    location = models.ForeignKey(StockLocation, on_delete=models.PROTECT, related_name="entries")
    invoice_number = models.CharField("factura", max_length=80, blank=True)
    document_date = models.DateField("fecha")
    status = models.CharField(max_length=12, choices=DocumentStatus.choices, default=DocumentStatus.DRAFT)
    notes = models.TextField("notas", blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_entries")
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-document_date", "-id"]

    def __str__(self):
        return self.reference


class EntryLine(models.Model):
    class ReceivedCondition(models.TextChoices):
        ACCEPTED = "accepted", "Aceptado"
        QUARANTINE = "quarantine", "Cuarentena"

    entry = models.ForeignKey(Entry, on_delete=models.CASCADE, related_name="lines")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="entry_lines")
    quantity = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))])
    lot_code = models.CharField("lote", max_length=80, blank=True)
    production_date = models.DateField("fecha de producción", null=True, blank=True)
    expiration_date = models.DateField("fecha de vencimiento", null=True, blank=True)
    received_condition = models.CharField(
        "condición recibida", max_length=16, choices=ReceivedCondition.choices,
        default=ReceivedCondition.ACCEPTED, blank=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["entry", "product", "lot_code"], name="unique_entry_product_lot")
        ]


class Exit(models.Model):
    class Reason(models.TextChoices):
        SALE = "sale", "Venta"
        CONSUMPTION = "consumption", "Consumo interno"
        RETURN = "return", "Devolución"
        DAMAGE = "damage", "Daño o pérdida"
        OTHER = "other", "Otro"

    recipient = models.ForeignKey(
        "Recipient", null=True, blank=True, on_delete=models.PROTECT, related_name="exits", verbose_name="destinatario"
    )

    reference = models.CharField("referencia", max_length=50, unique=True)
    location = models.ForeignKey(StockLocation, on_delete=models.PROTECT, related_name="exits")
    destination = models.CharField("destino", max_length=180, blank=True)
    reason = models.CharField("motivo", max_length=16, choices=Reason.choices, default=Reason.CONSUMPTION)
    document_date = models.DateField("fecha")
    status = models.CharField(max_length=12, choices=DocumentStatus.choices, default=DocumentStatus.DRAFT)
    notes = models.TextField("notas", blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_exits")
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-document_date", "-id"]

    def __str__(self):
        return self.reference


class ExitLine(models.Model):
    exit = models.ForeignKey(Exit, on_delete=models.CASCADE, related_name="lines")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="exit_lines")
    quantity = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])

    class Meta:
        constraints = [models.UniqueConstraint(fields=["exit", "product"], name="unique_exit_product")]


class Recipient(models.Model):
    name = models.CharField("nombre", max_length=180)
    identification = models.CharField("identificación", max_length=60, blank=True)
    contact = models.CharField("contacto", max_length=120, blank=True)
    address = models.CharField("dirección", max_length=240, blank=True)
    is_active = models.BooleanField("activo", default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "destinatario"
        verbose_name_plural = "destinatarios"

    def __str__(self):
        return self.name


class ExitAllocation(models.Model):
    line = models.ForeignKey(ExitLine, on_delete=models.CASCADE, related_name="allocations")
    lot = models.ForeignKey(Lot, on_delete=models.PROTECT, related_name="exit_allocations")
    quantity = models.DecimalField("cantidad", max_digits=12, decimal_places=2)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["line", "lot"], name="unique_exit_line_lot")]


class Adjustment(models.Model):
    reference = models.CharField("referencia", max_length=50, unique=True)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="adjustments")
    location = models.ForeignKey(StockLocation, on_delete=models.PROTECT, related_name="adjustments")
    lot = models.ForeignKey(Lot, null=True, blank=True, on_delete=models.PROTECT, related_name="adjustments")
    quantity_delta = models.DecimalField("variación", max_digits=12, decimal_places=2)
    reason = models.CharField("motivo", max_length=240)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_adjustments")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.reference


class StockMovement(models.Model):
    class Kind(models.TextChoices):
        ENTRY = "entry", "Entrada"
        EXIT = "exit", "Salida"
        ADJUSTMENT = "adjustment", "Ajuste"

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="movements")
    location = models.ForeignKey(StockLocation, on_delete=models.PROTECT, related_name="movements")
    lot = models.ForeignKey(Lot, null=True, blank=True, on_delete=models.PROTECT, related_name="movements")
    kind = models.CharField("tipo", max_length=12, choices=Kind.choices)
    quantity_delta = models.DecimalField("variación", max_digits=12, decimal_places=2)
    reference = models.CharField("referencia", max_length=50)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="stock_movements")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["product", "location", "created_at"])]

    def __str__(self):
        return f"{self.reference} · {self.quantity_delta}"

# Create your models here.
