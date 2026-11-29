from decimal import Decimal

from django.db import models

from inventory.models import Product


class Supplier(models.Model):
    name = models.CharField("nombre", max_length=180)
    tax_id = models.CharField("identificación fiscal", max_length=40, unique=True)
    contact_name = models.CharField("contacto", max_length=140, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField("teléfono", max_length=40, blank=True)
    address = models.TextField("dirección", blank=True)
    notes = models.TextField("notas", blank=True)
    is_active = models.BooleanField("activo", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class SupplierProduct(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name="product_links")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="supplier_links")
    supplier_sku = models.CharField("SKU del proveedor", max_length=80, blank=True)
    last_cost = models.DecimalField("último costo", max_digits=12, decimal_places=2, default=Decimal("0.00"))
    lead_time_days = models.PositiveSmallIntegerField("días de entrega", default=0)
    is_preferred = models.BooleanField("preferido", default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["supplier", "product"], name="unique_supplier_product")]

    def __str__(self):
        return f"{self.supplier} · {self.product}"

# Create your models here.
