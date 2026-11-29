import csv

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render

from inventory.models import Category, Product
from movements.models import StockMovement


def filtered_data(request):
    products = Product.objects.select_related("category").prefetch_related("stock_levels")
    movements = StockMovement.objects.select_related("product", "location", "user")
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
        },
    )


@login_required
def export_movements_csv(request):
    _, movements, _ = filtered_data(request)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="movimientos_aurora.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(("Fecha", "Referencia", "Tipo", "SKU", "Producto", "Ubicación", "Variación", "Usuario"))
    for movement in movements:
        writer.writerow(
            (
                movement.created_at.strftime("%d/%m/%Y %H:%M"),
                movement.reference,
                movement.get_kind_display(),
                movement.product.sku,
                movement.product.name,
                movement.location.code,
                movement.quantity_delta,
                movement.user.username if movement.user else "Sistema",
            )
        )
    return response

# Create your views here.
