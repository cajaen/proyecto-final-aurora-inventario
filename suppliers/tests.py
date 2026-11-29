from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile

from .models import Supplier


class SupplierViewTests(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user("supplier-manager", password="test-pass-123")
        UserProfile.objects.create(user=self.manager, role=UserProfile.Role.MANAGER)
        self.client.force_login(self.manager)

    def test_manager_can_create_supplier(self):
        response = self.client.post(
            reverse("suppliers:supplier_create"),
            {
                "name": "Proveedor integrado",
                "tax_id": "SUP-TEST-001",
                "contact_name": "Contacto",
                "email": "contacto@test.local",
                "phone": "6000-0000",
                "address": "Panamá",
                "notes": "Prueba",
                "is_active": "on",
                "products-TOTAL_FORMS": "3",
                "products-INITIAL_FORMS": "0",
                "products-MIN_NUM_FORMS": "0",
                "products-MAX_NUM_FORMS": "1000",
            },
        )
        supplier = Supplier.objects.get(tax_id="SUP-TEST-001")
        self.assertRedirects(response, reverse("suppliers:supplier_detail", args=[supplier.pk]))

# Create your tests here.
