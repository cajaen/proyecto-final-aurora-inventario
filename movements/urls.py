from django.urls import path

from . import views

app_name = "movements"

urlpatterns = [
    path("", views.movement_list, name="movement_list"),
    path("entradas/nueva/", views.entry_create, name="entry_create"),
    path("salidas/nueva/", views.exit_create, name="exit_create"),
    path("ajustes/nuevo/", views.adjustment_create, name="adjustment_create"),
]
