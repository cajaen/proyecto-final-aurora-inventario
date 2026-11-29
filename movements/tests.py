from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile
from inventory.models import Category, Product, StockLevel, StockLocation
from suppliers.models import Supplier

from .models import DocumentStatus, Entry, EntryLine, Exit, ExitLine, StockMovement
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
        self.assertRedirects(response, reverse("movements:movement_list"))
        self.assertEqual(Entry.objects.get(reference="ENT-WEB-001").status, DocumentStatus.CONFIRMED)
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
        self.assertRedirects(response, reverse("movements:movement_list"))
        self.assertEqual(Exit.objects.get(reference="SAL-WEB-001").status, DocumentStatus.DRAFT)
        self.assertEqual(StockLevel.objects.get(product=self.product, location=self.location).quantity, Decimal("2"))

    def test_auditor_cannot_open_operational_form(self):
        auditor = User.objects.create_user("auditor", password="test-pass-123")
        UserProfile.objects.create(user=auditor, role=UserProfile.Role.AUDITOR)
        self.client.force_login(auditor)
        response = self.client.get(reverse("movements:adjustment_create"))
        self.assertEqual(response.status_code, 403)

# Create your tests here.
