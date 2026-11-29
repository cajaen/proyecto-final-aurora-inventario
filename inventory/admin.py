from django.contrib import admin

from .models import Category, Lot, LotStock, Product, ProductImage, StockLevel, StockLocation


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


class LotStockInline(admin.TabularInline):
    model = LotStock
    extra = 0


@admin.register(Lot)
class LotAdmin(admin.ModelAdmin):
    list_display = ("code", "product", "expiration_date", "control_status", "received_at")
    list_filter = ("control_status", "expiration_date", "product__category")
    search_fields = ("code", "product__sku", "product__name")
    inlines = (LotStockInline,)

# Register your models here.
