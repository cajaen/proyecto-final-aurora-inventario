from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile
from inventory.models import Category, Lot, LotStock, Product, StockLevel, StockLocation
from suppliers.models import Supplier

from .forms import EntryForm, EntryLineForm, ExitForm
from .models import DocumentStatus, Entry, EntryLine, Exit, ExitAllocation, ExitLine, Recipient, StockMovement
from .services import confirm_entry, confirm_exit


class MovementServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("operator", password="test-pass-123")
        self.category = Category.objects.create(name="Pruebas")
        self.product = Product.objects.create(sku="MOV-001", name="Producto movimiento", category=self.category, cost=Decimal("4"))
        self.location = StockLocation.objects.create(name="Bodega", code="BOD")
        self.supplier = Supplier.objects.create(name="Proveedor", tax_id="TAX-001")

    def test_confirm_entry_increases_stock_and_creates_ledger(self):
        entry = Entry.objects.create(reference="ENT-001", supplier=self.supplier, location=self.location, document_date=date.today(), created_by=self.user)
        EntryLine.objects.create(entry=entry, product=self.product, quantity=Decimal("8"), unit_cost=Decimal("5"))
        confirm_entry(entry, self.user)
        entry.refresh_from_db()
        self.assertEqual(entry.status, DocumentStatus.CONFIRMED)
        self.assertEqual(StockLevel.objects.get(product=self.product, location=self.location).quantity, Decimal("8"))
        self.assertEqual(StockMovement.objects.get(reference="ENT-001").quantity_delta, Decimal("8"))

    def test_confirm_exit_never_allows_negative_stock(self):
        StockLevel.objects.create(product=self.product, location=self.location, quantity=Decimal("2"))
        exit_document = Exit.objects.create(reference="SAL-001", location=self.location, document_date=date.today(), created_by=self.user)
        ExitLine.objects.create(exit=exit_document, product=self.product, quantity=Decimal("3"))
        with self.assertRaisesMessage(ValidationError, "Existencia insuficiente"):
            confirm_exit(exit_document, self.user)
        self.assertEqual(StockLevel.objects.get(product=self.product, location=self.location).quantity, Decimal("2"))

    def test_confirm_exit_reduces_available_stock(self):
        StockLevel.objects.create(product=self.product, location=self.location, quantity=Decimal("10"))
        exit_document = Exit.objects.create(reference="SAL-002", location=self.location, document_date=date.today(), created_by=self.user)
        ExitLine.objects.create(exit=exit_document, product=self.product, quantity=Decimal("4"))
        confirm_exit(exit_document, self.user)
        self.assertEqual(StockLevel.objects.get(product=self.product, location=self.location).quantity, Decimal("6"))

    def test_confirm_exit_allocates_earliest_valid_lot_first(self):
        self.product.shelf_life_type = Product.ShelfLifeType.EXPIRATION
        self.product.min_dispatch_days = 3
        self.product.save()
        StockLevel.objects.create(product=self.product, location=self.location, quantity=Decimal("12"))
        later = Lot.objects.create(
            product=self.product, code="LATE", expiration_date=date.today() + timedelta(days=40)
        )
        earlier = Lot.objects.create(
            product=self.product, code="EARLY", expiration_date=date.today() + timedelta(days=10)
        )
        LotStock.objects.create(lot=later, location=self.location, quantity=Decimal("7"))
        LotStock.objects.create(lot=earlier, location=self.location, quantity=Decimal("5"))
        exit_document = Exit.objects.create(
            reference="SAL-FEFO", location=self.location, document_date=date.today(), created_by=self.user
        )
        line = ExitLine.objects.create(exit=exit_document, product=self.product, quantity=Decimal("6"))

        confirm_exit(exit_document, self.user)

        allocations = list(ExitAllocation.objects.filter(line=line).order_by("lot__expiration_date"))
        self.assertEqual([(row.lot.code, row.quantity) for row in allocations], [("EARLY", Decimal("5")), ("LATE", Decimal("1"))])
        earlier.stock_by_location.get(location=self.location).refresh_from_db()
        self.assertEqual(earlier.stock_by_location.get(location=self.location).quantity, Decimal("0"))

    def test_confirm_exit_rejects_expired_and_quarantined_lots(self):
        StockLevel.objects.create(product=self.product, location=self.location, quantity=Decimal("8"))
        expired = Lot.objects.create(
            product=self.product, code="EXPIRED", expiration_date=date.today() - timedelta(days=1)
        )
        held = Lot.objects.create(product=self.product, code="HELD", control_status=Lot.ControlStatus.QUARANTINE)
        LotStock.objects.create(lot=expired, location=self.location, quantity=Decimal("4"))
        LotStock.objects.create(lot=held, location=self.location, quantity=Decimal("4"))
        exit_document = Exit.objects.create(
            reference="SAL-BLOCKED", location=self.location, document_date=date.today(), created_by=self.user
        )
        ExitLine.objects.create(exit=exit_document, product=self.product, quantity=Decimal("1"))

        with self.assertRaisesMessage(ValidationError, "No hay existencia despachable"):
            confirm_exit(exit_document, self.user)


class MovementViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("web-operator", password="test-pass-123")
        UserProfile.objects.create(user=self.user, role=UserProfile.Role.OPERATOR)
        self.category = Category.objects.create(name="Operaciones web")
        self.product = Product.objects.create(sku="WEB-001", name="Producto web", category=self.category, cost=Decimal("4"))
        self.location = StockLocation.objects.create(name="Bodega web", code="WEB")
        self.supplier = Supplier.objects.create(name="Proveedor web", tax_id="WEB-TAX")
        self.client.force_login(self.user)

    def line_management(self):
        return {
            "lines-TOTAL_FORMS": "4",
            "lines-INITIAL_FORMS": "0",
            "lines-MIN_NUM_FORMS": "1",
            "lines-MAX_NUM_FORMS": "1000",
        }

    def test_operator_can_create_and_confirm_entry(self):
        payload = {
            "reference": "ENT-WEB-001",
            "supplier": self.supplier.pk,
            "location": self.location.pk,
            "invoice_number": "FAC-01",
            "document_date": date.today().isoformat(),
            "notes": "Recepción de prueba",
            "lines-0-product": self.product.pk,
            "lines-0-quantity": "5",
            "lines-0-unit_cost": "6.25",
            "action": "confirm",
            **self.line_management(),
        }
        response = self.client.post(reverse("movements:entry_create"), payload)
        entry = Entry.objects.get(reference="ENT-WEB-001")
        self.assertRedirects(response, reverse("movements:entry_detail", args=[entry.pk]))
        self.assertEqual(entry.status, DocumentStatus.CONFIRMED)
        self.assertEqual(StockLevel.objects.get(product=self.product, location=self.location).quantity, Decimal("5"))

    def test_operator_can_open_document_forms(self):
        for route_name, expected_text in (
            ("movements:entry_create", "Nueva entrada"),
            ("movements:exit_create", "Nueva salida"),
            ("movements:adjustment_create", "Nuevo ajuste"),
        ):
            response = self.client.get(reverse(route_name))
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, expected_text)

    def test_entry_form_uses_spanish_document_labels(self):
        response = self.client.get(reverse("movements:entry_create"))

        self.assertContains(response, "Proveedor")
        self.assertContains(response, "Ubicación")
        self.assertContains(response, "Seleccione una condición")
        self.assertNotContains(response, ">Supplier<")
        self.assertNotContains(response, ">Location<")
        self.assertNotContains(response, "Select an option")

    def test_failed_exit_remains_draft_without_changing_stock(self):
        StockLevel.objects.create(product=self.product, location=self.location, quantity=Decimal("2"))
        payload = {
            "reference": "SAL-WEB-001",
            "location": self.location.pk,
            "destination": "Área técnica",
            "reason": Exit.Reason.CONSUMPTION,
            "document_date": date.today().isoformat(),
            "notes": "Solicitud superior a la existencia",
            "lines-0-product": self.product.pk,
            "lines-0-quantity": "3",
            "action": "confirm",
            **self.line_management(),
        }
        response = self.client.post(reverse("movements:exit_create"), payload)
        exit_document = Exit.objects.get(reference="SAL-WEB-001")
        self.assertRedirects(response, reverse("movements:exit_detail", args=[exit_document.pk]))
        self.assertEqual(exit_document.status, DocumentStatus.DRAFT)
        self.assertEqual(StockLevel.objects.get(product=self.product, location=self.location).quantity, Decimal("2"))

    def test_manager_can_create_recipient(self):
        self.user.inventory_profile.role = UserProfile.Role.MANAGER
        self.user.inventory_profile.save()
        response = self.client.post(
            reverse("movements:recipient_create"),
            {
                "name": "Sucursal Norte", "identification": "CLI-001", "contact": "Ana",
                "address": "Colón", "is_active": "on",
            },
        )
        recipient = Recipient.objects.get(name="Sucursal Norte", is_active=True)
        self.assertRedirects(response, reverse("movements:recipient_detail", args=[recipient.pk]))
        self.assertEqual(self.client.get(reverse("movements:recipient_detail", args=[recipient.pk])).status_code, 200)

    def test_recipient_detail_shows_delivery_map_for_registered_address(self):
        recipient = Recipient.objects.create(
            name="Sucursal Vía España",
            contact="Bodega de sucursal",
            address="Vía España, Ciudad de Panamá",
        )

        response = self.client.get(reverse("movements:recipient_detail", args=[recipient.pk]))

        self.assertContains(response, "Ubicación de entrega")
        self.assertContains(response, "maps.google.com/maps")
        self.assertContains(response, "Abrir en Google Maps")

    def test_entry_and_exit_detail_pages_are_available(self):
        entry = Entry.objects.create(
            reference="ENT-DETAIL", supplier=self.supplier, location=self.location,
            document_date=date.today(), created_by=self.user,
        )
        exit_document = Exit.objects.create(
            reference="SAL-DETAIL", location=self.location, document_date=date.today(), created_by=self.user,
        )
        self.assertEqual(self.client.get(reverse("movements:entry_detail", args=[entry.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("movements:exit_detail", args=[exit_document.pk])).status_code, 200)

    def test_auditor_cannot_open_operational_form(self):
        auditor = User.objects.create_user("auditor", password="test-pass-123")
        UserProfile.objects.create(user=auditor, role=UserProfile.Role.AUDITOR)
        self.client.force_login(auditor)
        response = self.client.get(reverse("movements:adjustment_create"))
        self.assertEqual(response.status_code, 403)


class MovementFormLabelTests(TestCase):
    def test_document_fields_are_presented_in_spanish(self):
        entry_form = EntryForm()
        exit_form = ExitForm()
        line_form = EntryLineForm()

        self.assertEqual(entry_form.fields["supplier"].label, "Proveedor")
        self.assertEqual(entry_form.fields["location"].label, "Ubicación")
        self.assertEqual(exit_form.fields["location"].label, "Ubicación")
        self.assertEqual(line_form.fields["received_condition"].choices[0], ("", "Seleccione una condición"))
