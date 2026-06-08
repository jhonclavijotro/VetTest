from django import forms

from owners.models import Owner

from .models import Pet


class PetForm(forms.ModelForm):
    owner_choice = forms.ChoiceField(
        choices=[("existing", "Dueño existente"), ("new", "Nuevo dueño")],
        widget=forms.RadioSelect(attrs={"class": "form-check-input"}),
        initial="existing",
        label="Tipo de dueño",
    )
    new_owner_name = forms.CharField(
        required=False,
        label="Nombre del nuevo dueño",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Nombre completo"}),
    )
    new_owner_phone = forms.CharField(
        required=False,
        label="Teléfono",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "555-0000"}),
    )
    new_owner_email = forms.EmailField(
        required=False,
        label="Email",
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "correo@ejemplo.com"}),
    )
    new_owner_address = forms.CharField(
        required=False,
        label="Dirección",
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Dirección"}),
    )

    class Meta:
        model = Pet
        fields = ["name", "species", "breed", "age", "weight", "photo", "owner"]
        widgets = {
            "age": forms.NumberInput(attrs={"class": "form-control"}),
            "weight": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if not hasattr(field.widget, "attrs") or "class" not in field.widget.attrs:
                continue
            if field.widget.attrs.get("class") == "form-control":
                continue
            field.widget.attrs.setdefault("class", "form-control")
        self.fields["owner"].required = False
        self.fields["owner"].widget.attrs["class"] = "form-control"
        self.fields["owner"].label = "Seleccionar dueño"
        self.fields["owner"].empty_label = "--- Seleccione un dueño ---"

    def clean(self):
        cleaned_data = super().clean()
        owner_choice = cleaned_data.get("owner_choice")
        if owner_choice == "new":
            name = cleaned_data.get("new_owner_name")
            if not name:
                self.add_error("new_owner_name", "Este campo es obligatorio para un nuevo dueño.")
            cleaned_data.pop("owner", None)
        elif owner_choice == "existing":
            if not cleaned_data.get("owner"):
                self.add_error("owner", "Seleccione un dueño existente.")
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        owner_choice = self.cleaned_data.get("owner_choice")
        if owner_choice == "new":
            owner = Owner.objects.create(
                name=self.cleaned_data["new_owner_name"],
                phone=self.cleaned_data.get("new_owner_phone", ""),
                email=self.cleaned_data.get("new_owner_email", ""),
                address=self.cleaned_data.get("new_owner_address", ""),
            )
            instance.owner = owner
        if commit:
            instance.save()
            self._save_m2m()
        return instance
