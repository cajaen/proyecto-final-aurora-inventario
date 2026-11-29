from django.urls import path

from . import views

app_name = "inventory"

urlpatterns = [
    path("lotes/", views.lot_list, name="lot_list"),
    path("lotes/<int:pk>/", views.lot_detail, name="lot_detail"),
    path("lotes/<int:pk>/estado/", views.lot_update_status, name="lot_update_status"),
    path("productos/", views.product_list, name="product_list"),
    path("productos/nuevo/", views.product_create, name="product_create"),
    path("productos/<int:pk>/", views.product_detail, name="product_detail"),
    path("productos/<int:pk>/editar/", views.product_update, name="product_update"),
    path("productos/<int:pk>/desactivar/", views.product_archive, name="product_archive"),
    path("categorias/", views.category_manage, name="category_manage"),
]
