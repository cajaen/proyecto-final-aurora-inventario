from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import UserProfile
from inventory.models import Category, Product, ProductImage, StockLocation
from movements.models import Entry, EntryLine, Exit, ExitLine, Recipient
from movements.services import confirm_entry, confirm_exit
from suppliers.models import Supplier, SupplierProduct


PRODUCTS = (
    ("ALI-001", "Arroz premium", "GranoSol", "Saco de 5 kg", "alimentos", Product.ShelfLifeType.BEST_BEFORE, "12.50", "18.95", "15", 30),
    ("ALI-002", "Leche entera UHT", "Lácteos del Valle", "Caja de 12 x 1 L", "alimentos", Product.ShelfLifeType.EXPIRATION, "10.80", "16.25", "20", 20),
    ("ALI-003", "Galletas integrales", "BuenDía", "Caja de 24 paquetes", "alimentos", Product.ShelfLifeType.BEST_BEFORE, "14.40", "21.90", "12", 15),
    ("BEB-001", "Néctar de naranja", "Frutalia", "Caja de 12 x 500 ml", "bebidas", Product.ShelfLifeType.BEST_BEFORE, "8.65", "13.50", "18", 15),
    ("HIG-001", "Jabón líquido antibacterial", "VidaCare", "Caja de 12 x 500 ml", "higiene", Product.ShelfLifeType.NONE, "19.50", "29.75", "10", 0),
    ("LIM-001", "Detergente multiuso", "BrilloMax", "Caja de 8 x 1 L", "limpieza", Product.ShelfLifeType.NONE, "16.20", "24.90", "10", 0),
    ("LIM-002", "Desinfectante concentrado", "Sanix", "Caja de 6 x 2 L", "limpieza", Product.ShelfLifeType.EXPIRATION, "21.00", "31.50", "8", 30),
    ("EMP-001", "Bolsas biodegradables", "EcoPack", "Paquete de 100 unidades", "empaque", Product.ShelfLifeType.NONE, "5.40", "8.75", "25", 0),
)


class Command(BaseCommand):
    help = "Crea usuarios, productos, lotes y movimientos realistas para Mercadex."

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(
            username="admin_user", defaults={"email": "admin@mercadex.test", "is_staff": True, "is_superuser": True}
        )
        admin.is_staff = True
        admin.is_superuser = True
        admin.set_password("admin1234")
        admin.save()
        UserProfile.objects.update_or_create(
            user=admin, defaults={"role": UserProfile.Role.ADMIN, "job_title": "Administrador de Mercadex"}
        )
        operator, _ = User.objects.get_or_create(
            username="cajaen", defaults={"first_name": "Carlos", "last_name": "Jaen"}
        )
        operator.set_password("carlos1234")
        operator.save()
        UserProfile.objects.update_or_create(
            user=operator, defaults={"role": UserProfile.Role.MANAGER, "job_title": "Encargado de inventario"}
        )

        category_data = {
            "alimentos": ("Alimentos secos", "Productos alimenticios de rotación controlada."),
            "bebidas": ("Bebidas", "Bebidas empacadas para distribución."),
            "higiene": ("Higiene personal", "Artículos de cuidado e higiene."),
            "limpieza": ("Limpieza", "Productos de limpieza y desinfección."),
            "empaque": ("Empaque", "Materiales auxiliares de distribución."),
        }
        categories = {
            key: Category.objects.get_or_create(name=name, defaults={"description": description})[0]
            for key, (name, description) in category_data.items()
        }
        location, _ = StockLocation.objects.get_or_create(
            code="BOD-01", defaults={"name": "Bodega principal", "description": "Centro de distribución Mercadex"}
        )
        supplier, _ = Supplier.objects.get_or_create(
            tax_id="155-700-001",
            defaults={"name": "Distribuciones del Istmo", "contact_name": "María González", "email": "despachos@istmo.example", "phone": "+507 6000-1800"},
        )
        recipient, _ = Recipient.objects.get_or_create(
            name="Sucursal Vía España", defaults={"contact": "Bodega de sucursal", "address": "Ciudad de Panamá"}
        )

        products = {}
        for sku, name, brand, presentation, category_key, shelf_life, cost, price, minimum, min_days in PRODUCTS:
            product, _ = Product.objects.update_or_create(
                sku=sku,
                defaults={
                    "name": name, "brand": brand, "presentation": presentation,
                    "category": categories[category_key],
                    "description": f"{name} para distribución mayorista, identificado por lote y presentación.",
                    "cost": Decimal(cost), "price": Decimal(price), "minimum_stock": Decimal(minimum),
                    "shelf_life_type": shelf_life, "storage_condition": Product.StorageCondition.AMBIENT,
                    "min_dispatch_days": min_days, "is_active": True,
                },
            )
            products[sku] = product
            ProductImage.objects.update_or_create(
                product=product, sort_order=0,
                defaults={"external_url": f"https://placehold.co/900x900/EEF7FF/0071E3?text={name.replace(' ', '+')}", "alt_text": name, "is_primary": True},
            )
            SupplierProduct.objects.update_or_create(
                supplier=supplier, product=product,
                defaults={"supplier_sku": f"DIST-{sku}", "last_cost": product.cost, "lead_time_days": 4, "is_preferred": True},
            )

        if not Entry.objects.filter(reference="REC-DEMO-001").exists():
            entry = Entry.objects.create(
                reference="REC-DEMO-001", supplier=supplier, location=location,
                document_date=date.today() - timedelta(days=5), created_by=operator,
                notes="Recepción de mercancía para demostración de lotes y vigencia.",
            )
            expiry_days = {"ALI-001": 180, "ALI-002": 24, "ALI-003": 75, "BEB-001": 42, "LIM-002": 45}
            for index, (sku, product) in enumerate(products.items(), start=1):
                expiration = date.today() + timedelta(days=expiry_days[sku]) if sku in expiry_days else None
                EntryLine.objects.create(
                    entry=entry, product=product, quantity=Decimal(28 + index * 3), unit_cost=product.cost,
                    lot_code=f"MX-{date.today():%y%m}-{index:03d}", production_date=date.today() - timedelta(days=20),
                    expiration_date=expiration,
                )
            confirm_entry(entry, operator)

        if not Exit.objects.filter(reference="SAL-DEMO-001").exists():
            exit_document = Exit.objects.create(
                reference="SAL-DEMO-001", location=location, recipient=recipient, destination=recipient.name,
                reason=Exit.Reason.OTHER, document_date=date.today() - timedelta(days=1), created_by=operator,
                notes="Despacho de demostración con selección FEFO.",
            )
            for sku, quantity in (("ALI-001", "4"), ("ALI-002", "6"), ("LIM-001", "3")):
                ExitLine.objects.create(exit=exit_document, product=products[sku], quantity=Decimal(quantity))
            confirm_exit(exit_document, operator)

        self.stdout.write(self.style.SUCCESS("Datos de Mercadex creados o actualizados."))
        self.stdout.write("Administrador: admin_user / admin1234")
        self.stdout.write("Encargado: cajaen / carlos1234")
