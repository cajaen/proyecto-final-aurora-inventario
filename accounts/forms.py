from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import UserProfile


class InventoryUserCreationForm(UserCreationForm):
    role = forms.ChoiceField(label="Rol", choices=UserProfile.Role.choices)
    job_title = forms.CharField(label="Cargo", max_length=100, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            UserProfile.objects.update_or_create(
                user=user,
                defaults={"role": self.cleaned_data["role"], "job_title": self.cleaned_data["job_title"]},
            )
        return user


class InventoryUserUpdateForm(forms.ModelForm):
    role = forms.ChoiceField(label="Rol", choices=UserProfile.Role.choices)
    job_title = forms.CharField(label="Cargo", max_length=100, required=False)

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "is_active")
        labels = {"is_active": "Cuenta activa"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        profile = getattr(self.instance, "inventory_profile", None)
        if profile:
            self.fields["role"].initial = profile.role
            self.fields["job_title"].initial = profile.job_title

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            UserProfile.objects.update_or_create(
                user=user,
                defaults={"role": self.cleaned_data["role"], "job_title": self.cleaned_data["job_title"]},
            )
        return user
