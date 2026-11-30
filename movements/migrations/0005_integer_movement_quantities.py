from decimal import Decimal, ROUND_HALF_UP

import django.core.validators
from django.db import migrations, models


def as_integer(value):
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def normalize_movement_quantities(apps, schema_editor):
    positive_models = (
        apps.get_model("movements", "EntryLine"),
        apps.get_model("movements", "ExitLine"),
        apps.get_model("movements", "ExitAllocation"),
    )
    signed_models = (
        apps.get_model("movements", "Adjustment"),
        apps.get_model("movements", "StockMovement"),
    )

    for model in positive_models:
        for row in model.objects.all().iterator():
            row.quantity = max(1, as_integer(row.quantity))
            row.save(update_fields=["quantity"])

    for model in signed_models:
        for row in model.objects.all().iterator():
            row.quantity_delta = as_integer(row.quantity_delta)
            row.save(update_fields=["quantity_delta"])


class Migration(migrations.Migration):

    dependencies = [
        ("inventory", "0005_integer_inventory_quantities"),
        ("movements", "0004_remove_entryline_unique_entry_product_and_more"),
    ]

    operations = [
        migrations.RunPython(normalize_movement_quantities, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="entryline",
            name="quantity",
            field=models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)]),
        ),
        migrations.AlterField(
            model_name="exitline",
            name="quantity",
            field=models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)]),
        ),
        migrations.AlterField(
            model_name="exitallocation",
            name="quantity",
            field=models.PositiveIntegerField(
                validators=[django.core.validators.MinValueValidator(1)], verbose_name="cantidad"
            ),
        ),
        migrations.AlterField(
            model_name="adjustment",
            name="quantity_delta",
            field=models.IntegerField(verbose_name="variación"),
        ),
        migrations.AlterField(
            model_name="stockmovement",
            name="quantity_delta",
            field=models.IntegerField(verbose_name="variación"),
        ),
    ]
