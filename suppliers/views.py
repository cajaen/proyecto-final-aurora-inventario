from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import AuditEvent
from accounts.permissions import require_manager

from .forms import SupplierForm, SupplierProductInlineFormSet
from .models import Supplier


@login_required
def supplier_list(request):
    query = request.GET.get("q", "").strip()
    suppliers = Supplier.objects.annotate(product_count=Count("product_links"))
    if query:
        suppliers = suppliers.filter(Q(name__icontains=query) | Q(tax_id__icontains=query) | Q(contact_name__icontains=query))
    return render(request, "suppliers/supplier_list.html", {"suppliers": suppliers, "query": query})


@login_required
def supplier_detail(request, pk):
    supplier = get_object_or_404(Supplier.objects.prefetch_related("product_links__product", "entries"), pk=pk)
    return render(request, "suppliers/supplier_detail.html", {"supplier": supplier})


def supplier_form_view(request, supplier=None):
    require_manager(request.user)
    is_new = supplier is None
    form = SupplierForm(request.POST or None, instance=supplier)
    formset = SupplierProductInlineFormSet(request.POST or None, instance=supplier, prefix="products")
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        supplier = form.save()
        formset.instance = supplier
        formset.save()
        action = "create_supplier" if is_new else "update_supplier"
        AuditEvent.objects.create(user=request.user, action=action, resource="Supplier", resource_id=str(supplier.pk))
        messages.success(request, f"Los datos de {supplier.name} fueron guardados.")
        return redirect("suppliers:supplier_detail", pk=supplier.pk)
    return render(request, "suppliers/supplier_form.html", {"form": form, "formset": formset, "supplier": supplier})


@login_required
def supplier_create(request):
    return supplier_form_view(request)


@login_required
def supplier_update(request, pk):
    return supplier_form_view(request, get_object_or_404(Supplier, pk=pk))

# Create your views here.
