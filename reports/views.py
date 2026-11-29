from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from inventory.models import Product
from movements.models import StockMovement


@login_required
def report_index(request):
    products = Product.objects.select_related("category").prefetch_related("stock_levels")
    low_stock = [product for product in products if product.is_low_stock]
    inventory_value = sum(product.current_stock * product.cost for product in products)
    return render(
        request,
        "reports/report_index.html",
        {
            "low_stock": low_stock,
            "inventory_value": inventory_value,
            "movement_count": StockMovement.objects.count(),
            "product_count": products.count(),
        },
    )

# Create your views here.
