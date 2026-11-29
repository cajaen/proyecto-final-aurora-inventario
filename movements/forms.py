from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory

from .models import Adjustment, Entry, EntryLine, Exit, ExitLine


class DateInput(forms.DateInput):
    input_type = "date"


class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = ("reference", "supplier", "location", "invoice_number", "document_date", "notes")
        widgets = {"document_date": DateInput(), "notes": forms.Textarea(attrs={"rows": 3})}


class ExitForm(forms.ModelForm):
    class Meta:
        model = Exit
        fields = ("reference", "location", "destination", "reason", "document_date", "notes")
        widgets = {"document_date": DateInput(), "notes": forms.Textarea(attrs={"rows": 3})}


class AdjustmentForm(forms.ModelForm):
    class Meta:
        model = Adjustment
        fields = ("reference", "product", "location", "quantity_delta", "reason")
        widgets = {"reason": forms.Textarea(attrs={"rows": 3})}

    def clean_quantity_delta(self):
        quantity = self.cleaned_data["quantity_delta"]
        if quantity == 0:
            raise forms.ValidationError("La variación debe ser distinta de cero.")
        return quantity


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


EntryLineFormSet = inlineformset_factory(
    Entry,
    EntryLine,
    fields=("product", "quantity", "unit_cost"),
    formset=UniqueProductFormSet,
    extra=4,
    min_num=1,
    validate_min=True,
    can_delete=True,
)

ExitLineFormSet = inlineformset_factory(
    Exit,
    ExitLine,
    fields=("product", "quantity"),
    formset=UniqueProductFormSet,
    extra=4,
    min_num=1,
    validate_min=True,
    can_delete=True,
)
