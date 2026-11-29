from django.urls import path

from . import views

app_name = "movements"

urlpatterns = [
    path("", views.movement_list, name="movement_list"),
    path("entradas/nueva/", views.entry_create, name="entry_create"),
    path("entradas/<int:pk>/", views.entry_detail, name="entry_detail"),
    path("entradas/<int:pk>/confirmar/", views.entry_confirm, name="entry_confirm"),
    path("entradas/<int:pk>/anular/", views.entry_cancel, name="entry_cancel"),
    path("salidas/nueva/", views.exit_create, name="exit_create"),
    path("salidas/<int:pk>/", views.exit_detail, name="exit_detail"),
    path("salidas/<int:pk>/confirmar/", views.exit_confirm, name="exit_confirm"),
    path("salidas/<int:pk>/anular/", views.exit_cancel, name="exit_cancel"),
    path("ajustes/nuevo/", views.adjustment_create, name="adjustment_create"),
    path("destinatarios/", views.recipient_list, name="recipient_list"),
    path("destinatarios/nuevo/", views.recipient_create, name="recipient_create"),
    path("destinatarios/<int:pk>/", views.recipient_detail, name="recipient_detail"),
    path("destinatarios/<int:pk>/editar/", views.recipient_update, name="recipient_update"),
]
