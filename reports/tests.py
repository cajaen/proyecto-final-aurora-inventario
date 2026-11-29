from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from inventory.models import Category, Product, StockLocation
from movements.models import StockMovement


class ReportViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("report-viewer", password="test-pass-123")
        category = Category.objects.create(name="Reportes")
        product = Product.objects.create(sku="REP-001", name="Producto exportable", category=category)
        location = StockLocation.objects.create(name="Reporte", code="REP")
        StockMovement.objects.create(product=product, location=location, kind=StockMovement.Kind.ENTRY, quantity_delta=Decimal("4"), reference="ENT-REP", user=self.user)
        self.client.force_login(self.user)

    def test_csv_export_contains_filtered_movement(self):
        response = self.client.get(reverse("reports:export_movements_csv"), {"kind": StockMovement.Kind.ENTRY})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv; charset=utf-8")
        self.assertIn("Producto exportable", response.content.decode("utf-8"))

    def test_report_page_renders_filters_and_export(self):
        response = self.client.get(reverse("reports:report_index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, ">CSV<")
        self.assertContains(response, "Producto exportable")

    def test_pdf_export_is_a_valid_pdf_document(self):
        response = self.client.get(reverse("reports:export_inventory_pdf"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))

# Create your tests here.
