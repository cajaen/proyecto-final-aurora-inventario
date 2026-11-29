from django import forms

from .models import Category, Product, ProductImage


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "parent", "description", "is_active")
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class ProductForm(forms.ModelForm):
    image_file = forms.ImageField(label="Imagen del producto", required=False)
    image_url = forms.URLField(label="URL de imagen", required=False, assume_scheme="https")

    class Meta:
        model = Product
        fields = (
            "sku",
            "barcode",
            "name",
            "description",
            "category",
            "unit",
            "cost",
            "price",
            "minimum_stock",
            "is_active",
        )
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def clean(self):
        cleaned = super().clean()
        image_file = cleaned.get("image_file")
        if image_file and image_file.size > 5 * 1024 * 1024:
            self.add_error("image_file", "La imagen no puede superar 5 MB.")
        if image_file and cleaned.get("image_url"):
            raise forms.ValidationError("Utilice un archivo o una URL para la imagen inicial, no ambos.")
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
