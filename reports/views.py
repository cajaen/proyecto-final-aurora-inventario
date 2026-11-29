import csv
from datetime import date, timedelta
from html import escape

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render

from inventory.models import Category, Lot, Product
from movements.models import StockMovement
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def filtered_data(request):
    products = Product.objects.select_related("category").prefetch_related("stock_levels")
    movements = StockMovement.objects.select_related("product", "location", "lot", "user")
    category = request.GET.get("category", "").strip()
    kind = request.GET.get("kind", "").strip()
    date_from = request.GET.get("from", "").strip()
    date_to = request.GET.get("to", "").strip()
    if category:
        products = products.filter(category__slug=category)
        movements = movements.filter(product__category__slug=category)
    if kind in StockMovement.Kind.values:
        movements = movements.filter(kind=kind)
    if date_from:
        movements = movements.filter(created_at__date__gte=date_from)
    if date_to:
        movements = movements.filter(created_at__date__lte=date_to)
    return products, movements, {"category": category, "kind": kind, "from": date_from, "to": date_to}


@login_required
def report_index(request):
    products, movements, filters = filtered_data(request)
    low_stock = [product for product in products if product.is_low_stock]
    inventory_value = sum(product.current_stock * product.cost for product in products)
    expiring_lots = Lot.objects.filter(
        expiration_date__range=(date.today(), date.today() + timedelta(days=30)),
        stock_by_location__quantity__gt=0,
    ).select_related("product").distinct()
    expired_lots = Lot.objects.filter(
        expiration_date__lt=date.today(), stock_by_location__quantity__gt=0
    ).select_related("product").distinct()
    return render(
        request,
        "reports/report_index.html",
        {
            "low_stock": low_stock,
            "inventory_value": inventory_value,
            "movement_count": movements.count(),
            "product_count": products.count(),
            "movements": movements[:20],
            "categories": Category.objects.filter(is_active=True),
            "kinds": StockMovement.Kind.choices,
            "filters": filters,
            "expiring_lots": expiring_lots,
            "expired_lots": expired_lots,
        },
    )


@login_required
def export_movements_csv(request):
    _, movements, _ = filtered_data(request)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="movimientos_mercadex.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(("Fecha", "Referencia", "Tipo", "SKU", "Producto", "Lote", "Ubicación", "Variación", "Usuario"))
    for movement in movements:
        writer.writerow(
            (
                movement.created_at.strftime("%d/%m/%Y %H:%M"),
                movement.reference,
                movement.get_kind_display(),
                movement.product.sku,
                movement.product.name,
                movement.lot.code if movement.lot else "",
                movement.location.code,
                movement.quantity_delta,
                movement.user.username if movement.user else "Sistema",
            )
        )
    return response


@login_required
def export_inventory_pdf(request):
    products, movements, filters = filtered_data(request)
    product_list = list(products)
    movement_list = list(movements)
    total_value = sum(product.current_stock * product.cost for product in product_list)
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="reporte_inventario_mercadex.pdf"'
    document = SimpleDocTemplate(
        response,
        pagesize=landscape(letter),
        rightMargin=14 * mm,
        leftMargin=14 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm,
        title="Reporte de inventario Mercadex",
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph("<b>Mercadex · Control de mercancía</b>", styles["Title"]),
        Paragraph("Reporte general de existencias y movimientos", styles["Heading2"]),
        Spacer(1, 4 * mm),
        Paragraph(
            f"Productos: <b>{len(product_list)}</b> &nbsp;&nbsp; "
            f"Movimientos: <b>{len(movement_list)}</b> &nbsp;&nbsp; "
            f"Valorización: <b>${total_value:.2f}</b>",
            styles["BodyText"],
        ),
        Paragraph(
            "Filtros: " + escape(", ".join(f"{key}={value}" for key, value in filters.items() if value) or "sin filtros"),
            styles["BodyText"],
        ),
        Spacer(1, 5 * mm),
        Paragraph("<b>Existencias por producto</b>", styles["Heading3"]),
    ]
    product_rows = [["SKU", "Producto", "Categoría", "Existencia", "Mínimo", "Costo", "Valor"]]
    for product in product_list:
        product_rows.append(
            [
                product.sku,
                Paragraph(escape(product.name), styles["BodyText"]),
                product.category.name,
                str(product.current_stock),
                str(product.minimum_stock),
                f"${product.cost:.2f}",
                f"${product.current_stock * product.cost:.2f}",
            ]
        )
    story.append(build_table(product_rows, [24, 64, 42, 25, 25, 27, 30]))
    story.extend([Spacer(1, 6 * mm), Paragraph("<b>Movimientos</b>", styles["Heading3"])])
    movement_rows = [["Fecha", "Referencia", "Tipo", "Producto", "Lote", "Ubicación", "Variación"]]
    for movement in movement_list:
        movement_rows.append(
            [
                movement.created_at.strftime("%d/%m/%Y %H:%M"),
                movement.reference,
                movement.get_kind_display(),
                Paragraph(escape(movement.product.name), styles["BodyText"]),
                movement.lot.code if movement.lot else "—",
                movement.location.code,
                str(movement.quantity_delta),
            ]
        )
    story.append(build_table(movement_rows, [32, 33, 23, 60, 30, 24, 23]))
    document.build(story)
    return response


def build_table(rows, widths_mm):
    table = Table(rows, colWidths=[width * mm for width in widths_mm], repeatRows=1, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF5FF")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#075A9D")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D8DEE8")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFD")]),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table

# Create your views here.
