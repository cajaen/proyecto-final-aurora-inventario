from decimal import Decimal, ROUND_HALF_UP

from django.db import migrations, models


def as_integer(value):
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def normalize_inventory_quantities(apps, schema_editor):
    Product = apps.get_model("inventory", "Product")
    StockLevel = apps.get_model("inventory", "StockLevel")
    LotStock = apps.get_model("inventory", "LotStock")

    for product in Product.objects.all().iterator():
        product.minimum_stock = max(0, as_integer(product.minimum_stock))
        product.save(update_fields=["minimum_stock"])

    for model in (StockLevel, LotStock):
        for row in model.objects.all().iterator():
            row.quantity = max(0, as_integer(row.quantity))
            row.save(update_fields=["quantity"])


class Migration(migrations.Migration):

    dependencies = [
        ("inventory", "0004_use_local_demo_product_images"),
    ]

    operations = [
        migrations.RunPython(normalize_inventory_quantities, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="product",
            name="minimum_stock",
            field=models.PositiveIntegerField(default=0, verbose_name="existencia mínima"),
        ),
        migrations.AlterField(
            model_name="stocklevel",
            name="quantity",
            field=models.PositiveIntegerField(default=0, verbose_name="cantidad"),
        ),
        migrations.AlterField(
            model_name="lotstock",
            name="quantity",
            field=models.PositiveIntegerField(default=0, verbose_name="cantidad"),
        ),
    ]
