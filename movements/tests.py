from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase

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

# Create your tests here.
