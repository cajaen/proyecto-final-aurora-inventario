from django.contrib import admin

from .models import Category, Product, ProductImage, StockLevel, StockLocation


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0


class StockLevelInline(admin.TabularInline):
    model = StockLevel
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("sku", "name", "category", "unit", "is_active", "updated_at")
    list_filter = ("is_active", "category", "unit")
    search_fields = ("sku", "barcode", "name")
    inlines = (ProductImageInline, StockLevelInline)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)


admin.site.register(StockLocation)

# Register your models here.
