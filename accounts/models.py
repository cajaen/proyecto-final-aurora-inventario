from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    class Role(models.TextChoices):
        ADMIN = "admin", "Administrador"
        MANAGER = "manager", "Encargado de inventario"
        OPERATOR = "operator", "Operador"
        AUDITOR = "auditor", "Auditor"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="inventory_profile")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.OPERATOR)
    job_title = models.CharField("cargo", max_length=100, blank=True)

    def __str__(self):
        return f"{self.user.get_username()} · {self.get_role_display()}"


class AuditEvent(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=80)
    resource = models.CharField(max_length=120)
    resource_id = models.CharField(max_length=64, blank=True)
    detail = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action}: {self.resource}"

# Create your models here.
