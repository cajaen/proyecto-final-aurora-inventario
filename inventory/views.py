from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from movements.models import StockMovement
from suppliers.models import Supplier

from .forms import ProductForm
from .models import Category, Product


@login_required
def dashboard(request):
    products = Product.objects.prefetch_related("stock_levels")
    low_stock = [product for product in products if product.is_low_stock]
    context = {
        "product_count": products.count(),
        "category_count": Category.objects.filter(is_active=True).count(),
        "supplier_count": Supplier.objects.filter(is_active=True).count(),
        "low_stock": low_stock[:5],
        "low_stock_count": len(low_stock),
        "recent_movements": StockMovement.objects.select_related("product", "location", "user")[:6],
    }
    return render(request, "dashboard.html", context)


@login_required
def product_list(request):
    products = Product.objects.select_related("category").prefetch_related("images", "stock_levels")
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    view_mode = request.GET.get("view", "grid")
    if view_mode not in {"grid", "list", "details", "compact"}:
        view_mode = "grid"
    if query:
        products = products.filter(Q(name__icontains=query) | Q(sku__icontains=query) | Q(barcode__icontains=query))
    selected_category = None
    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=selected_category)
    ordering = request.GET.get("order", "name")
    allowed_ordering = {"name", "-name", "sku", "-updated_at", "price", "-price"}
    products = products.order_by(ordering if ordering in allowed_ordering else "name")
    context = {
        "products": products,
        "categories": Category.objects.filter(is_active=True).select_related("parent"),
        "query": query,
        "selected_category": selected_category,
        "view_mode": view_mode,
        "ordering": ordering,
    }
    return render(request, "inventory/product_list.html", context)


@login_required
def product_detail(request, pk):
    product = get_object_or_404(
        Product.objects.select_related("category").prefetch_related("images", "stock_levels__location", "supplier_links__supplier"),
        pk=pk,
    )
    return render(request, "inventory/product_detail.html", {"product": product})


@login_required
def product_create(request):
    form = ProductForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        product = form.save()
        return redirect(product)
    return render(request, "inventory/product_form.html", {"form": form, "title": "Nuevo producto"})

# Create your views here.
