from django.contrib import admin

from .models import Adjustment, Entry, EntryLine, Exit, ExitAllocation, ExitLine, Recipient, StockMovement


class EntryLineInline(admin.TabularInline):
    model = EntryLine
    extra = 1


class ExitLineInline(admin.TabularInline):
    model = ExitLine
    extra = 1


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ("reference", "supplier", "location", "document_date", "status")
    list_filter = ("status", "location")
    inlines = (EntryLineInline,)


@admin.register(Exit)
class ExitAdmin(admin.ModelAdmin):
    list_display = ("reference", "location", "reason", "document_date", "status")
    list_filter = ("status", "reason", "location")
    inlines = (ExitLineInline,)


admin.site.register(Adjustment)
admin.site.register(StockMovement)
admin.site.register(Recipient)
admin.site.register(ExitAllocation)

# Register your models here.
