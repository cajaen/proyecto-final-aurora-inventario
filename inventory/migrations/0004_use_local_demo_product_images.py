from django.db import migrations


DEMO_SKUS = (
    "ALI-001", "ALI-002", "ALI-003", "BEB-001", "EMP-001", "HIG-001",
    "LIM-001", "LIM-002", "MOB-001", "MOB-002", "OFI-001", "OFI-002",
    "RED-001", "RED-002", "TEC-001", "TEC-002", "TEC-003", "TEC-004",
)


def use_local_product_images(apps, schema_editor):
    ProductImage = apps.get_model("inventory", "ProductImage")
    for sku in DEMO_SKUS:
        ProductImage.objects.filter(
            product__sku=sku,
            external_url__contains="placehold.co",
        ).update(external_url=f"/static/img/products/{sku.lower()}.png")


class Migration(migrations.Migration):
    dependencies = [("inventory", "0003_migrate_stock_to_lots")]

    operations = [migrations.RunPython(use_local_product_images, migrations.RunPython.noop)]
