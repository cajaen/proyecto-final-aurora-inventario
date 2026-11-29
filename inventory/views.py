from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import AuditEvent
from accounts.permissions import require_manager
from movements.models import StockMovement
from suppliers.models import Supplier

from .forms import CategoryForm, ProductForm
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
    require_manager(request.user)
    form = ProductForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        product = form.save()
        AuditEvent.objects.create(user=request.user, action="create_product", resource="Product", resource_id=str(product.pk))
        messages.success(request, f"El producto {product.name} fue creado.")
        return redirect(product)
    return render(request, "inventory/product_form.html", {"form": form, "title": "Nuevo producto"})


@login_required
def product_update(request, pk):
    require_manager(request.user)
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if request.method == "POST" and form.is_valid():
        product = form.save()
        AuditEvent.objects.create(user=request.user, action="update_product", resource="Product", resource_id=str(product.pk))
        messages.success(request, f"Los cambios de {product.name} fueron guardados.")
        return redirect(product)
    return render(request, "inventory/product_form.html", {"form": form, "title": "Editar producto", "product": product})


@login_required
@require_POST
def product_archive(request, pk):
    require_manager(request.user)
    product = get_object_or_404(Product, pk=pk)
    product.is_active = False
    product.save(update_fields=["is_active", "updated_at"])
    AuditEvent.objects.create(user=request.user, action="archive_product", resource="Product", resource_id=str(product.pk))
    messages.success(request, f"{product.name} fue desactivado sin eliminar su historial.")
    return redirect("inventory:product_list")


@login_required
def category_manage(request):
    require_manager(request.user)
    form = CategoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        category = form.save()
        AuditEvent.objects.create(user=request.user, action="create_category", resource="Category", resource_id=str(category.pk))
        messages.success(request, f"La categoría {category.name} fue creada.")
        return redirect("inventory:category_manage")
    categories = Category.objects.select_related("parent").order_by("parent__name", "name")
    return render(request, "inventory/category_manage.html", {"form": form, "categories": categories})

# Create your views here.
