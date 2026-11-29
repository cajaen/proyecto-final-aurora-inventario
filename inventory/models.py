from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField("nombre", max_length=120)
    slug = models.SlugField(unique=True, blank=True)
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT, related_name="children")
    description = models.TextField("descripción", blank=True)
    is_active = models.BooleanField("activa", default=True)

    class Meta:
        verbose_name = "categoría"
        verbose_name_plural = "categorías"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "categoria"
            candidate = base
            counter = 2
            while Category.objects.exclude(pk=self.pk).filter(slug=candidate).exists():
                candidate = f"{base}-{counter}"
                counter += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.parent} / {self.name}" if self.parent else self.name


class StockLocation(models.Model):
    name = models.CharField("nombre", max_length=120)
    code = models.CharField("código", max_length=20, unique=True)
    description = models.CharField("descripción", max_length=200, blank=True)
    is_active = models.BooleanField("activa", default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} · {self.name}"


class Product(models.Model):
    class Unit(models.TextChoices):
        UNIT = "unit", "Unidad"
        BOX = "box", "Caja"
        PACK = "pack", "Paquete"
        KG = "kg", "Kilogramo"
        LITER = "liter", "Litro"

    class ShelfLifeType(models.TextChoices):
        NONE = "none", "No perecedero"
        BEST_BEFORE = "best_before", "Consumo preferente"
        EXPIRATION = "expiration", "Fecha de vencimiento"

    class StorageCondition(models.TextChoices):
        AMBIENT = "ambient", "Temperatura ambiente"
        REFRIGERATED = "refrigerated", "Refrigerado"
        FROZEN = "frozen", "Congelado"
        CONTROLLED = "controlled", "Condición especial"

    sku = models.CharField("SKU", max_length=40, unique=True)
    barcode = models.CharField("código de barras", max_length=80, blank=True, unique=True, null=True)
    name = models.CharField("nombre", max_length=180)
    brand = models.CharField("marca", max_length=120, blank=True)
    presentation = models.CharField("presentación", max_length=120, blank=True)
    description = models.TextField("descripción", blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    unit = models.CharField("unidad", max_length=12, choices=Unit.choices, default=Unit.UNIT)
    cost = models.DecimalField("costo", max_digits=12, decimal_places=2, default=Decimal("0.00"))
    price = models.DecimalField("precio", max_digits=12, decimal_places=2, default=Decimal("0.00"))
    minimum_stock = models.DecimalField("existencia mínima", max_digits=12, decimal_places=2, default=Decimal("0.00"))
    shelf_life_type = models.CharField(
        "control de vigencia", max_length=16, choices=ShelfLifeType.choices, default=ShelfLifeType.NONE
    )
    storage_condition = models.CharField(
        "condición de almacenamiento",
        max_length=16,
        choices=StorageCondition.choices,
        default=StorageCondition.AMBIENT,
    )
    min_dispatch_days = models.PositiveSmallIntegerField(
        "vigencia mínima para despacho (días)", default=0,
        help_text="Días de vigencia que debe conservar el producto al momento de salir.",
    )
    is_active = models.BooleanField("activo", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.sku} · {self.name}"

    def get_absolute_url(self):
        return reverse("inventory:product_detail", args=[self.pk])

    @property
    def current_stock(self):
        lot_rows = LotStock.objects.filter(lot__product=self)
        if lot_rows.exists():
            return sum((row.quantity for row in lot_rows), Decimal("0.00"))
        return sum((row.quantity for row in self.stock_levels.all()), Decimal("0.00"))

    @property
    def is_low_stock(self):
        return self.current_stock <= self.minimum_stock

    @property
    def primary_image_url(self):
        image = self.images.filter(is_primary=True).first() or self.images.first()
        return image.source_url if image else "/static/img/product-placeholder.svg"


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField("archivo", upload_to="products/%Y/%m/", blank=True)
    external_url = models.URLField("URL externa", blank=True)
    alt_text = models.CharField("texto alternativo", max_length=180, blank=True)
    is_primary = models.BooleanField("principal", default=False)
    sort_order = models.PositiveSmallIntegerField("orden", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "id"]

    def clean(self):
        if bool(self.image) == bool(self.external_url):
            raise ValidationError("Seleccione un archivo o una URL, pero no ambos.")

    def save(self, *args, **kwargs):
        if self.is_primary:
            ProductImage.objects.filter(product=self.product, is_primary=True).exclude(pk=self.pk).update(is_primary=False)
        super().save(*args, **kwargs)

    @property
    def source_url(self):
        if self.image:
            return self.image.url
        return self.external_url or "/static/img/product-placeholder.svg"

    def __str__(self):
        return self.alt_text or f"Imagen de {self.product.name}"


class StockLevel(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="stock_levels")
    location = models.ForeignKey(StockLocation, on_delete=models.PROTECT, related_name="stock_levels")
    quantity = models.DecimalField("cantidad", max_digits=12, decimal_places=2, default=Decimal("0.00"))
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["product", "location"], name="unique_product_location")]

    def __str__(self):
        return f"{self.product.sku} en {self.location.code}: {self.quantity}"


class Lot(models.Model):
    class ControlStatus(models.TextChoices):
        AVAILABLE = "available", "Disponible"
        QUARANTINE = "quarantine", "En cuarentena"
        BLOCKED = "blocked", "Bloqueado"
        RECALLED = "recalled", "Retirado"

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="lots")
    supplier = models.ForeignKey(
        "suppliers.Supplier", null=True, blank=True, on_delete=models.PROTECT, related_name="lots"
    )
    code = models.CharField("lote", max_length=80)
    production_date = models.DateField("fecha de producción", null=True, blank=True)
    expiration_date = models.DateField("fecha de vencimiento", null=True, blank=True)
    received_at = models.DateField("fecha de recepción", default=date.today)
    control_status = models.CharField(
        "estado", max_length=16, choices=ControlStatus.choices, default=ControlStatus.AVAILABLE
    )
    notes = models.CharField("observaciones", max_length=240, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["expiration_date", "received_at", "code"]
        constraints = [models.UniqueConstraint(fields=["product", "code"], name="unique_product_lot_code")]

    def clean(self):
        if self.production_date and self.expiration_date and self.production_date > self.expiration_date:
            raise ValidationError("La fecha de producción no puede ser posterior al vencimiento.")
        if self.product_id and self.product.shelf_life_type != Product.ShelfLifeType.NONE and not self.expiration_date:
            raise ValidationError("Los productos perecederos requieren una fecha de vencimiento.")

    @property
    def days_to_expiry(self):
        return (self.expiration_date - date.today()).days if self.expiration_date else None

    @property
    def freshness_status(self):
        days = self.days_to_expiry
        if days is None:
            return "Sin vencimiento"
        if days < 0:
            return "Vencido"
        if days <= 7:
            return "Vence en 7 días"
        if days <= 30:
            return "Vence en 30 días"
        if days <= 60:
            return "Vence en 60 días"
        if days <= 90:
            return "Vence en 90 días"
        return "Vigente"

    @property
    def total_quantity(self):
        return sum((row.quantity for row in self.stock_by_location.all()), Decimal("0.00"))

    def __str__(self):
        return f"{self.product.sku} · Lote {self.code}"


class LotStock(models.Model):
    lot = models.ForeignKey(Lot, on_delete=models.CASCADE, related_name="stock_by_location")
    location = models.ForeignKey(StockLocation, on_delete=models.PROTECT, related_name="lot_stocks")
    quantity = models.DecimalField("cantidad", max_digits=12, decimal_places=2, default=Decimal("0.00"))
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["lot", "location"], name="unique_lot_location")]
        ordering = ["lot__expiration_date", "lot__received_at"]

    def __str__(self):
        return f"{self.lot} en {self.location.code}: {self.quantity}"

# Create your models here.
