from django.urls import path

from . import views

app_name = "reports"

urlpatterns = [
    path("", views.report_index, name="report_index"),
    path("movimientos.csv", views.export_movements_csv, name="export_movements_csv"),
    path("inventario.pdf", views.export_inventory_pdf, name="export_inventory_pdf"),
]
