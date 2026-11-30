from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory

from .models import Supplier, SupplierProduct


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ("name", "tax_id", "contact_name", "email", "phone", "address", "notes", "is_active")
        widgets = {"address": forms.Textarea(attrs={"rows": 3}), "notes": forms.Textarea(attrs={"rows": 3})}


class SupplierProductForm(forms.ModelForm):
    class Meta:
        model = SupplierProduct
        fields = ("product", "supplier_sku", "last_cost", "lead_time_days", "is_preferred")
        labels = {"product": "Producto"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].empty_label = "Seleccione un producto"
        self.fields["product"].required = False
        self.fields["last_cost"].required = False
        self.fields["lead_time_days"].required = False

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("product"):
            cleaned["last_cost"] = cleaned.get("last_cost") or 0
            cleaned["lead_time_days"] = cleaned.get("lead_time_days") or 0
        return cleaned


class SupplierProductFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        products = []
        for form in self.forms:
            if not form.cleaned_data or form.cleaned_data.get("DELETE"):
                continue
            product = form.cleaned_data.get("product")
            if product and product in products:
                raise forms.ValidationError("Un producto no puede repetirse para el mismo proveedor.")
            if product:
                products.append(product)

    def save_new(self, form, commit=True):
        if not form.cleaned_data.get("product"):
            return None
        return super().save_new(form, commit=commit)


SupplierProductInlineFormSet = inlineformset_factory(
    Supplier,
    SupplierProduct,
    form=SupplierProductForm,
    fields=("product", "supplier_sku", "last_cost", "lead_time_days", "is_preferred"),
    formset=SupplierProductFormSet,
    extra=1,
    can_delete=True,
)
