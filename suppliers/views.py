from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render

from .models import Supplier


@login_required
def supplier_list(request):
    query = request.GET.get("q", "").strip()
    suppliers = Supplier.objects.annotate(product_count=Count("product_links"))
    if query:
        suppliers = suppliers.filter(Q(name__icontains=query) | Q(tax_id__icontains=query) | Q(contact_name__icontains=query))
    return render(request, "suppliers/supplier_list.html", {"suppliers": suppliers, "query": query})

# Create your views here.
