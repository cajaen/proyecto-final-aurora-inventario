import os

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import UserProfile


class Command(BaseCommand):
    help = "Crea el administrador inicial únicamente cuando las variables seguras están definidas."

    def handle(self, *args, **options):
        username = os.getenv("DJANGO_ADMIN_USERNAME", "").strip()
        password = os.getenv("DJANGO_ADMIN_PASSWORD", "")
        email = os.getenv("DJANGO_ADMIN_EMAIL", "").strip()
        if not username or not password:
            self.stdout.write("Administrador inicial omitido: no se proporcionaron credenciales.")
            return
        user, created = User.objects.get_or_create(username=username, defaults={"email": email})
        user.email = email or user.email
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        if created:
            user.set_password(password)
        user.save()
        UserProfile.objects.update_or_create(
            user=user,
            defaults={"role": UserProfile.Role.ADMIN, "job_title": "Administrador del sistema"},
        )
        self.stdout.write(self.style.SUCCESS("Administrador inicial disponible."))
