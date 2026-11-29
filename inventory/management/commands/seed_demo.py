from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import UserProfile
from inventory.models import Category, Product, ProductImage, StockLevel, StockLocation
from suppliers.models import Supplier, SupplierProduct


PRODUCTS = (
    ("TEC-001", "Base ergonómica para portátil", "accesorios", "39.90", "18", "8", "Base+ergonomica"),
    ("TEC-002", "Teclado inalámbrico compacto", "perifericos", "54.50", "24", "10", "Teclado"),
    ("TEC-003", "Mouse silencioso recargable", "perifericos", "28.95", "31", "12", "Mouse"),
    ("TEC-004", "Hub USB-C de siete puertos", "accesorios", "47.00", "9", "8", "Hub+USB-C"),
    ("OFI-001", "Cuaderno ejecutivo A5", "papeleria", "8.75", "65", "20", "Cuaderno+A5"),
    ("OFI-002", "Set de marcadores pastel", "papeleria", "12.40", "42", "15", "Marcadores"),
    ("MOB-001", "Silla de oficina lumbar", "mobiliario", "189.00", "7", "5", "Silla+oficina"),
    ("MOB-002", "Lámpara LED de escritorio", "mobiliario", "34.90", "14", "6", "Lampara+LED"),
    ("RED-001", "Cable de red Cat 6 de 3 m", "redes", "9.25", "80", "25", "Cable+Cat6"),
    ("RED-002", "Router Wi-Fi para oficina", "redes", "129.99", "5", "5", "Router+WiFi"),
)


class Command(BaseCommand):
    help = "Crea usuarios y datos variados para la demostración visual."

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(username="admin_user", defaults={"email": "admin@example.test", "is_staff": True, "is_superuser": True})
        admin.is_staff = True
        admin.is_superuser = True
        admin.set_password("admin1234")
        admin.save()
        UserProfile.objects.update_or_create(user=admin, defaults={"role": UserProfile.Role.ADMIN, "job_title": "Administrador del sistema"})

        operator, _ = User.objects.get_or_create(username="cajaen", defaults={"first_name": "Carlos", "last_name": "Jaen"})
        operator.set_password("carlos1234")
        operator.save()
        UserProfile.objects.update_or_create(user=operator, defaults={"role": UserProfile.Role.MANAGER, "job_title": "Encargado de inventario"})

        parent_categories = {
            "tecnologia": Category.objects.get_or_create(name="Tecnología", defaults={"description": "Equipos y accesorios tecnológicos"})[0],
            "oficina": Category.objects.get_or_create(name="Oficina", defaults={"description": "Materiales de uso administrativo"})[0],
        }
        categories = {
            "accesorios": Category.objects.get_or_create(name="Accesorios", parent=parent_categories["tecnologia"])[0],
            "perifericos": Category.objects.get_or_create(name="Periféricos", parent=parent_categories["tecnologia"])[0],
            "redes": Category.objects.get_or_create(name="Redes", parent=parent_categories["tecnologia"])[0],
            "papeleria": Category.objects.get_or_create(name="Papelería", parent=parent_categories["oficina"])[0],
            "mobiliario": Category.objects.get_or_create(name="Mobiliario", parent=parent_categories["oficina"])[0],
        }
        location, _ = StockLocation.objects.get_or_create(code="BOD-01", defaults={"name": "Bodega principal", "description": "Ubicación de demostración"})

        suppliers = [
            Supplier.objects.get_or_create(tax_id="155-100-001", defaults={"name": "Nova Tecnología", "contact_name": "Elena Ríos", "email": "ventas@nova.example", "phone": "+507 6000-1001"})[0],
            Supplier.objects.get_or_create(tax_id="155-100-002", defaults={"name": "Oficina Central", "contact_name": "Mario Díaz", "email": "pedidos@oficina.example", "phone": "+507 6000-1002"})[0],
            Supplier.objects.get_or_create(tax_id="155-100-003", defaults={"name": "Distribuidora Istmo", "contact_name": "Sofía León", "email": "contacto@istmo.example", "phone": "+507 6000-1003"})[0],
        ]

        for index, (sku, name, category_key, price, quantity, minimum, image_text) in enumerate(PRODUCTS):
            product, created = Product.objects.update_or_create(
                sku=sku,
                defaults={
                    "name": name,
                    "category": categories[category_key],
                    "description": "Producto de demostración con información preparada para validar las vistas del catálogo.",
                    "cost": (Decimal(price) * Decimal("0.68")).quantize(Decimal("0.01")),
                    "price": Decimal(price),
                    "minimum_stock": Decimal(minimum),
                    "is_active": True,
                },
            )
            StockLevel.objects.update_or_create(product=product, location=location, defaults={"quantity": Decimal(quantity)})
            ProductImage.objects.update_or_create(
                product=product,
                sort_order=0,
                defaults={
                    "external_url": f"https://placehold.co/900x900/EEF7FF/0071E3?text={image_text}",
                    "alt_text": f"Imagen temporal de {name}",
                    "is_primary": True,
                },
            )
            supplier = suppliers[index % len(suppliers)]
            SupplierProduct.objects.update_or_create(
                supplier=supplier,
                product=product,
                defaults={"supplier_sku": f"SUP-{sku}", "last_cost": product.cost, "lead_time_days": 4 + index % 5, "is_preferred": True},
            )

        self.stdout.write(self.style.SUCCESS("Datos de demostración creados."))
        self.stdout.write("Administrador: admin_user / admin1234")
        self.stdout.write("Encargado: cajaen / carlos1234")
