from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from accounts.models import UserProfile


class DeploymentReadinessTests(TestCase):
    def test_health_check_verifies_database(self):
        response = self.client.get(reverse("health_check"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_bootstrap_admin_uses_environment_credentials(self):
        values = {
            "DJANGO_ADMIN_USERNAME": "production-admin",
            "DJANGO_ADMIN_PASSWORD": "SecureProductionPass246!",
            "DJANGO_ADMIN_EMAIL": "admin@example.test",
        }
        with patch.dict("os.environ", values):
            call_command("bootstrap_admin", verbosity=0)
        user = User.objects.get(username="production-admin")
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.check_password("SecureProductionPass246!"))
        self.assertEqual(user.inventory_profile.role, UserProfile.Role.ADMIN)
