from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Product, ProductImage, StockLevel, StockLocation


class ProductModelTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Tecnología")
        self.location = StockLocation.objects.create(name="Principal", code="MAIN")
        self.product = Product.objects.create(
            sku="TEST-001",
            name="Producto de prueba",
            category=self.category,
            minimum_stock=Decimal("5"),
            price=Decimal("20"),
        )

    def test_placeholder_is_used_without_images(self):
        self.assertEqual(self.product.primary_image_url, "/static/img/product-placeholder.svg")

    def test_external_image_can_be_primary(self):
        ProductImage.objects.create(product=self.product, external_url="https://example.com/product.jpg", is_primary=True)
        self.assertEqual(self.product.primary_image_url, "https://example.com/product.jpg")

    def test_stock_is_summed_across_locations(self):
        StockLevel.objects.create(product=self.product, location=self.location, quantity=Decimal("7"))
        second = StockLocation.objects.create(name="Secundaria", code="SEC")
        StockLevel.objects.create(product=self.product, location=second, quantity=Decimal("3"))
        self.assertEqual(self.product.current_stock, Decimal("10"))


class ProductViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("viewer", password="test-pass-123")
        self.category = Category.objects.create(name="Tecnología")
        self.product = Product.objects.create(sku="TEST-002", name="Mouse de prueba", category=self.category)

    def test_catalog_requires_authentication(self):
        response = self.client.get(reverse("inventory:product_list"))
        self.assertEqual(response.status_code, 302)

    def test_all_supported_view_modes_render(self):
        self.client.force_login(self.user)
        for view_mode in ("grid", "list", "details", "compact"):
            with self.subTest(view_mode=view_mode):
                response = self.client.get(reverse("inventory:product_list"), {"view": view_mode})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["view_mode"], view_mode)

    def test_search_filters_products(self):
        self.client.force_login(self.user)
        Product.objects.create(sku="OTHER", name="Cuaderno", category=self.category)
        response = self.client.get(reverse("inventory:product_list"), {"q": "Mouse"})
        self.assertContains(response, "Mouse de prueba")
        self.assertNotContains(response, "Cuaderno")

# Create your tests here.
