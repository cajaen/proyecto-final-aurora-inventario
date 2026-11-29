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
