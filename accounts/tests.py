from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import UserProfile


class UserManagementTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("admin-test", "admin@test.local", "test-pass-123")

    def test_admin_can_create_user_with_role(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("accounts:user_create"),
            {
                "username": "new-operator",
                "first_name": "Nuevo",
                "last_name": "Operador",
                "email": "operator@test.local",
                "role": UserProfile.Role.OPERATOR,
                "job_title": "Auxiliar",
                "password1": "SecurePass246!",
                "password2": "SecurePass246!",
            },
        )
        self.assertRedirects(response, reverse("accounts:user_list"))
        self.assertEqual(User.objects.get(username="new-operator").inventory_profile.role, UserProfile.Role.OPERATOR)

    def test_non_admin_cannot_manage_users(self):
        auditor = User.objects.create_user("readonly", password="test-pass-123")
        UserProfile.objects.create(user=auditor, role=UserProfile.Role.AUDITOR)
        self.client.force_login(auditor)
        self.assertEqual(self.client.get(reverse("accounts:user_list")).status_code, 403)

# Create your tests here.
