from django import forms

from .models import Category, Lot, Product, ProductImage


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "parent", "description", "is_active")
        labels = {"parent": "Categoría superior"}
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["parent"].empty_label = "Sin categoría superior"


class ProductForm(forms.ModelForm):
    image_file = forms.ImageField(label="Imagen del producto", required=False)
    image_url = forms.URLField(label="URL de imagen", required=False, assume_scheme="https")

    class Meta:
        model = Product
        fields = (
            "sku",
            "barcode",
            "name",
            "brand",
            "presentation",
            "description",
            "category",
            "unit",
            "cost",
            "price",
            "minimum_stock",
            "shelf_life_type",
            "storage_condition",
            "min_dispatch_days",
            "is_active",
        )
        labels = {"category": "Categoría"}
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].empty_label = "Seleccione una categoría"
        self.fields["minimum_stock"].widget.attrs.update({"min": 0, "step": 1})
        for name in ("shelf_life_type", "storage_condition", "min_dispatch_days"):
            self.fields[name].required = False

    def clean(self):
        cleaned = super().clean()
        image_file = cleaned.get("image_file")
        if image_file and image_file.size > 5 * 1024 * 1024:
            self.add_error("image_file", "La imagen no puede superar 5 MB.")
        if image_file and cleaned.get("image_url"):
            raise forms.ValidationError("Utilice un archivo o una URL para la imagen inicial, no ambos.")
        cleaned["shelf_life_type"] = cleaned.get("shelf_life_type") or Product.ShelfLifeType.NONE
        cleaned["storage_condition"] = cleaned.get("storage_condition") or Product.StorageCondition.AMBIENT
        cleaned["min_dispatch_days"] = cleaned.get("min_dispatch_days") or 0
        return cleaned

    def save(self, commit=True):
        product = super().save(commit=commit)
        if commit and (self.cleaned_data.get("image_file") or self.cleaned_data.get("image_url")):
            ProductImage.objects.filter(product=product, is_primary=True).update(is_primary=False)
            ProductImage.objects.create(
                product=product,
                image=self.cleaned_data.get("image_file"),
                external_url=self.cleaned_data.get("image_url", ""),
                alt_text=product.name,
                is_primary=True,
            )
        return product


class LotStatusForm(forms.ModelForm):
    class Meta:
        model = Lot
        fields = ("control_status", "notes")
        widgets = {"notes": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.control_status == Lot.ControlStatus.RECALLED:
            self.fields["control_status"].choices = [
                (Lot.ControlStatus.RECALLED, Lot.ControlStatus.RECALLED.label)
            ]
            self.fields["control_status"].help_text = "Un lote retirado no puede volver a disponibilidad."
