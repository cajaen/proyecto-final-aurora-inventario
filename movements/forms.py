from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory

from .models import Adjustment, Entry, EntryLine, Exit, ExitLine, Recipient


class DateInput(forms.DateInput):
    input_type = "date"


class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = ("reference", "supplier", "location", "invoice_number", "document_date", "notes")
        labels = {"supplier": "Proveedor", "location": "Ubicación"}
        widgets = {"document_date": DateInput(), "notes": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["supplier"].empty_label = "Seleccione un proveedor"
        self.fields["location"].empty_label = "Seleccione una ubicación"


class ExitForm(forms.ModelForm):
    class Meta:
        model = Exit
        fields = ("reference", "location", "recipient", "destination", "reason", "document_date", "notes")
        labels = {"location": "Ubicación"}
        widgets = {"document_date": DateInput(), "notes": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["location"].empty_label = "Seleccione una ubicación"
        self.fields["recipient"].empty_label = "Seleccione un destinatario (opcional)"
        self.fields["recipient"].queryset = Recipient.objects.filter(is_active=True)
        self.fields["destination"].label = "Destino alternativo"


class AdjustmentForm(forms.ModelForm):
    class Meta:
        model = Adjustment
        fields = ("reference", "product", "location", "lot", "quantity_delta", "reason")
        labels = {"product": "Producto", "location": "Ubicación", "lot": "Lote"}
        widgets = {"reason": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].empty_label = "Seleccione un producto"
        self.fields["location"].empty_label = "Seleccione una ubicación"
        self.fields["lot"].empty_label = "Sin lote específico"
        self.fields["quantity_delta"].widget.attrs["step"] = 1

    def clean_quantity_delta(self):
        quantity = self.cleaned_data["quantity_delta"]
        if quantity == 0:
            raise forms.ValidationError("La variación debe ser distinta de cero.")
        return quantity


class RecipientForm(forms.ModelForm):
    class Meta:
        model = Recipient
        fields = ("name", "identification", "contact", "address", "is_active")
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}


class UniqueProductFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return
        products = []
        for form in self.forms:
            if not form.cleaned_data or form.cleaned_data.get("DELETE"):
                continue
            product = form.cleaned_data.get("product")
            if product in products:
                raise forms.ValidationError("Cada producto puede aparecer una sola vez en el documento.")
            if product:
                products.append(product)


class UniqueEntryLotFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return
        combinations = []
        for form in self.forms:
            if not form.cleaned_data or form.cleaned_data.get("DELETE"):
                continue
            product = form.cleaned_data.get("product")
            lot_code = (form.cleaned_data.get("lot_code") or "").strip().upper()
            key = (product, lot_code)
            if product and key in combinations:
                raise forms.ValidationError("El mismo producto y lote no puede repetirse en la recepción.")
            if product:
                combinations.append(key)


class EntryLineForm(forms.ModelForm):
    class Meta:
        model = EntryLine
        fields = (
            "product", "quantity", "unit_cost", "lot_code", "production_date", "expiration_date", "received_condition"
        )
        widgets = {"production_date": DateInput(), "expiration_date": DateInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].empty_label = "Seleccione un producto"
        self.fields["quantity"].widget.attrs.update({"min": 1, "step": 1})
        choices = [(value, label) for value, label in self.fields["received_condition"].choices if value]
        self.fields["received_condition"].choices = [("", "Seleccione una condición"), *choices]
        if not self.instance.pk:
            self.initial["received_condition"] = ""


class ExitLineForm(forms.ModelForm):
    class Meta:
        model = ExitLine
        fields = ("product", "quantity")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].empty_label = "Seleccione un producto"
        self.fields["quantity"].widget.attrs.update({"min": 1, "step": 1})


EntryLineFormSet = inlineformset_factory(
    Entry,
    EntryLine,
    form=EntryLineForm,
    fields=(
        "product", "quantity", "unit_cost", "lot_code", "production_date", "expiration_date", "received_condition"
    ),
    widgets={"production_date": DateInput(), "expiration_date": DateInput()},
    labels={
        "product": "Producto",
        "quantity": "Cantidad",
        "unit_cost": "Costo unitario",
        "lot_code": "Lote",
        "production_date": "Producción",
        "expiration_date": "Vencimiento",
        "received_condition": "Condición",
    },
    formset=UniqueEntryLotFormSet,
    extra=1,
    min_num=1,
    validate_min=True,
    can_delete=True,
)

ExitLineFormSet = inlineformset_factory(
    Exit,
    ExitLine,
    form=ExitLineForm,
    fields=("product", "quantity"),
    formset=UniqueProductFormSet,
    labels={"product": "Producto", "quantity": "Cantidad"},
    extra=1,
    min_num=1,
    validate_min=True,
    can_delete=True,
)
