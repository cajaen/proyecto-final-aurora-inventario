from django.contrib import admin

from .models import AuditEvent, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "job_title")
    list_filter = ("role",)


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "action", "resource", "resource_id")
    list_filter = ("action", "resource")
    readonly_fields = ("created_at",)

# Register your models here.
