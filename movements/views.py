from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Entry, Exit, StockMovement


@login_required
def movement_list(request):
    context = {
        "entries": Entry.objects.select_related("supplier", "location")[:8],
        "exits": Exit.objects.select_related("location")[:8],
        "movements": StockMovement.objects.select_related("product", "location", "user")[:12],
    }
    return render(request, "movements/movement_list.html", context)

# Create your views here.
