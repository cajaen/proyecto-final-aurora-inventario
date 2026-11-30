from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile

from .forms import CategoryForm, ProductForm
from .models import Category, Lot, Product, ProductImage, StockLevel, StockLocation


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


class InventoryFormTests(TestCase):
    def test_catalog_fields_are_presented_in_spanish(self):
        category_form = CategoryForm()
        product_form = ProductForm()

        self.assertEqual(category_form.fields["parent"].label, "Categoría superior")
        self.assertEqual(category_form.fields["parent"].empty_label, "Sin categoría superior")
        self.assertEqual(product_form.fields["category"].label, "Categoría")
        self.assertEqual(product_form.fields["category"].empty_label, "Seleccione una categoría")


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

    def test_parent_category_includes_products_from_its_subcategories(self):
        child = Category.objects.create(name="Periféricos", parent=self.category)
        Product.objects.create(sku="CHILD-001", name="Teclado hijo", category=child)
        self.client.force_login(self.user)

        response = self.client.get(reverse("inventory:product_list"), {"category": self.category.slug})

        self.assertContains(response, "Mouse de prueba")
        self.assertContains(response, "Teclado hijo")

    def test_catalog_renders_subcategories_as_a_nested_tree(self):
        Category.objects.create(name="Accesorios", parent=self.category)
        self.client.force_login(self.user)

        response = self.client.get(reverse("inventory:product_list"))

        self.assertContains(response, 'class="category-children"')
        self.assertContains(response, 'class="category-link category-child')

    def test_product_form_renders_catalog_labels_in_spanish(self):
        manager = User.objects.create_user("form-manager", password="test-pass-123")
        UserProfile.objects.create(user=manager, role=UserProfile.Role.MANAGER)
        self.client.force_login(manager)

        response = self.client.get(reverse("inventory:product_create"))

        self.assertContains(response, "Categoría")
        self.assertContains(response, "Seleccione una categoría")
        self.assertNotContains(response, ">Category<")
        self.assertNotContains(response, "Select an option")

    def test_manager_can_update_and_archive_product(self):
        manager = User.objects.create_user("manager", password="test-pass-123")
        UserProfile.objects.create(user=manager, role=UserProfile.Role.MANAGER)
        self.client.force_login(manager)
        response = self.client.post(
            reverse("inventory:product_update", args=[self.product.pk]),
            {
                "sku": self.product.sku,
                "barcode": "",
                "name": "Mouse actualizado",
                "description": "Descripción revisada",
                "category": self.category.pk,
                "unit": self.product.unit,
                "cost": "8.00",
                "price": "14.00",
                "minimum_stock": "2",
                "is_active": "on",
                "image_url": "",
            },
        )
        self.assertRedirects(response, self.product.get_absolute_url())
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, "Mouse actualizado")
        self.client.post(reverse("inventory:product_archive", args=[self.product.pk]))
        self.product.refresh_from_db()
        self.assertFalse(self.product.is_active)

    def test_manager_can_place_lot_in_quarantine(self):
        manager = User.objects.create_user("lot-manager", password="test-pass-123")
        UserProfile.objects.create(user=manager, role=UserProfile.Role.MANAGER)
        lot = Lot.objects.create(product=self.product, code="LOT-001")
        self.client.force_login(manager)
        response = self.client.post(
            reverse("inventory:lot_update_status", args=[lot.pk]),
            {"control_status": Lot.ControlStatus.QUARANTINE, "notes": "Pendiente de inspección"},
        )
        self.assertRedirects(response, reverse("inventory:lot_detail", args=[lot.pk]))
        lot.refresh_from_db()
        self.assertEqual(lot.control_status, Lot.ControlStatus.QUARANTINE)

    def test_recalled_lot_cannot_return_to_available(self):
        manager = User.objects.create_user("recall-manager", password="test-pass-123")
        UserProfile.objects.create(user=manager, role=UserProfile.Role.MANAGER)
        lot = Lot.objects.create(product=self.product, code="LOT-RECALL", control_status=Lot.ControlStatus.RECALLED)
        self.client.force_login(manager)
        self.client.post(
            reverse("inventory:lot_update_status", args=[lot.pk]),
            {"control_status": Lot.ControlStatus.AVAILABLE, "notes": "Intento de reversión"},
        )
        lot.refresh_from_db()
        self.assertEqual(lot.control_status, Lot.ControlStatus.RECALLED)
