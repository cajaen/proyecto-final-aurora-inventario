from datetime import date

from django.db import migrations


def migrate_stock_to_lots(apps, schema_editor):
    Lot = apps.get_model("inventory", "Lot")
    LotStock = apps.get_model("inventory", "LotStock")
    StockLevel = apps.get_model("inventory", "StockLevel")

    for stock in StockLevel.objects.filter(quantity__gt=0).select_related("product"):
        lot, _ = Lot.objects.get_or_create(
            product_id=stock.product_id,
            code=f"INICIAL-{stock.product.sku}",
            defaults={
                "received_at": date.today(),
                "control_status": "available",
                "notes": "Existencia inicial migrada al control por lotes.",
            },
        )
        LotStock.objects.get_or_create(
            lot_id=lot.id,
            location_id=stock.location_id,
            defaults={"quantity": stock.quantity},
        )


class Migration(migrations.Migration):
    dependencies = [("inventory", "0002_product_brand_product_min_dispatch_days_and_more")]

    operations = [migrations.RunPython(migrate_stock_to_lots, migrations.RunPython.noop)]
