from django.contrib import admin

from .models import Supplier, SupplierProduct


class SupplierProductInline(admin.TabularInline):
    model = SupplierProduct
    extra = 0


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("name", "tax_id", "contact_name", "phone", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "tax_id", "contact_name")
    inlines = (SupplierProductInline,)

# Register your models here.
