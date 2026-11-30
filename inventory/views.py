from django.contrib import messages
from django.contrib.auth.decorators import login_required
from datetime import date, timedelta

from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import AuditEvent
from accounts.permissions import require_manager
from movements.models import StockMovement
from suppliers.models import Supplier

from .forms import CategoryForm, LotStatusForm, ProductForm
from .models import Category, Lot, Product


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
        "expired_lot_count": Lot.objects.filter(
            expiration_date__lt=date.today(), stock_by_location__quantity__gt=0
        ).distinct().count(),
        "expiring_lot_count": Lot.objects.filter(
            expiration_date__range=(date.today(), date.today() + timedelta(days=30)),
            stock_by_location__quantity__gt=0,
        ).distinct().count(),
        "quarantine_lot_count": Lot.objects.filter(
            control_status=Lot.ControlStatus.QUARANTINE, stock_by_location__quantity__gt=0
        ).distinct().count(),
        "expiring_lots": Lot.objects.filter(
            expiration_date__isnull=False, stock_by_location__quantity__gt=0
        ).select_related("product").prefetch_related("stock_by_location")[:6],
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
        category_ids = [selected_category.pk]
        if selected_category.parent_id is None:
            category_ids.extend(selected_category.children.filter(is_active=True).values_list("pk", flat=True))
        products = products.filter(category_id__in=category_ids)
    ordering = request.GET.get("order", "name")
    allowed_ordering = {"name", "-name", "sku", "-updated_at", "price", "-price"}
    products = products.order_by(ordering if ordering in allowed_ordering else "name")
    context = {
        "products": products,
        "category_roots": Category.objects.filter(is_active=True, parent__isnull=True).prefetch_related(
            Prefetch("children", queryset=Category.objects.filter(is_active=True).order_by("name"))
        ),
        "query": query,
        "selected_category": selected_category,
        "view_mode": view_mode,
        "ordering": ordering,
    }
    return render(request, "inventory/product_list.html", context)


@login_required
def product_detail(request, pk):
    product = get_object_or_404(
        Product.objects.select_related("category").prefetch_related(
            "images", "stock_levels__location", "supplier_links__supplier",
            "lots__stock_by_location__location",
        ),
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


@login_required
def lot_list(request):
    lots = Lot.objects.select_related("product", "supplier").prefetch_related("stock_by_location__location")
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    expiry = request.GET.get("expiry", "").strip()
    if query:
        lots = lots.filter(Q(code__icontains=query) | Q(product__name__icontains=query) | Q(product__sku__icontains=query))
    if status:
        lots = lots.filter(control_status=status)
    today = date.today()
    if expiry == "expired":
        lots = lots.filter(expiration_date__lt=today)
    elif expiry == "30":
        lots = lots.filter(expiration_date__range=(today, today + timedelta(days=30)))
    elif expiry == "valid":
        lots = lots.filter(Q(expiration_date__gt=today + timedelta(days=30)) | Q(expiration_date__isnull=True))
    return render(request, "inventory/lot_list.html", {
        "lots": lots,
        "query": query,
        "selected_status": status,
        "selected_expiry": expiry,
        "status_choices": Lot.ControlStatus.choices,
    })


@login_required
def lot_detail(request, pk):
    lot = get_object_or_404(
        Lot.objects.select_related("product", "supplier").prefetch_related(
            "stock_by_location__location", "movements__location", "movements__user"
        ), pk=pk,
    )
    profile = getattr(request.user, "inventory_profile", None)
    can_manage = request.user.is_superuser or (profile and profile.role in {"admin", "manager"})
    return render(request, "inventory/lot_detail.html", {
        "lot": lot,
        "status_form": LotStatusForm(instance=lot),
        "can_manage": can_manage,
    })


@login_required
@require_POST
def lot_update_status(request, pk):
    require_manager(request.user)
    lot = get_object_or_404(Lot, pk=pk)
    previous_status = lot.control_status
    form = LotStatusForm(request.POST, instance=lot)
    if form.is_valid():
        lot = form.save()
        AuditEvent.objects.create(
            user=request.user,
            action="update_lot_status",
            resource="Lot",
            resource_id=str(lot.pk),
            detail={"from": previous_status, "to": lot.control_status},
        )
        messages.success(request, f"El lote {lot.code} ahora está {lot.get_control_status_display().lower()}.")
    else:
        messages.error(request, "No fue posible actualizar el estado del lote.")
    return redirect("inventory:lot_detail", pk=lot.pk)
