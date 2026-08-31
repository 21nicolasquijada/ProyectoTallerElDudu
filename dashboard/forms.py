from django import forms

from core.models import Oferta

# La foto se reencoda a WebP al guardar, así que aceptamos originales grandes
# (fotos de teléfono, HEIC) y dejamos que el servidor las comprima.
MAX_IMAGE_SIZE_MB = 15


class OfertaForm(forms.ModelForm):
    class Meta:
        model = Oferta
        fields = [
            "tipo",
            "titulo",
            "detalle",
            "descripcion",
            "precio_normal",
            "precio_oferta",
            "imagen",
            "orden",
            "activa",
        ]
        widgets = {
            "tipo": forms.Select(attrs={"class": "field-input"}),
            "titulo": forms.TextInput(
                attrs={"class": "field-input", "placeholder": "Ej: Neumático Michelin Primacy 4 195/65 R15"}
            ),
            "detalle": forms.TextInput(
                attrs={"class": "field-input", "placeholder": "Ej: Michelin · 195/65 R15"}
            ),
            "descripcion": forms.Textarea(
                attrs={"class": "field-input", "rows": 3, "placeholder": "Opcional"}
            ),
            "precio_normal": forms.NumberInput(
                attrs={"class": "field-input", "placeholder": "Opcional — se muestra tachado", "min": 0}
            ),
            "precio_oferta": forms.NumberInput(
                attrs={"class": "field-input", "placeholder": "Ej: 59990", "min": 0}
            ),
            "imagen": forms.ClearableFileInput(
                attrs={
                    "class": "field-input",
                    "accept": "image/*",
                    "capture": "environment",
                }
            ),
            "orden": forms.NumberInput(attrs={"class": "field-input", "min": 0, "placeholder": "0"}),
            "activa": forms.CheckboxInput(
                attrs={"class": "h-5 w-5 rounded border-white/20 text-shop-red focus:ring-shop-gold"}
            ),
        }

    def clean(self):
        cleaned = super().clean()
        precio_normal = cleaned.get("precio_normal")
        precio_oferta = cleaned.get("precio_oferta")
        if precio_normal and precio_oferta and precio_oferta >= precio_normal:
            self.add_error(
                "precio_oferta",
                "El precio de oferta tiene que ser menor al precio normal.",
            )
        return cleaned

    def clean_imagen(self):
        imagen = self.cleaned_data.get("imagen")
        if imagen and hasattr(imagen, "size") and imagen.size > MAX_IMAGE_SIZE_MB * 1024 * 1024:
            raise forms.ValidationError(
                f"La imagen pesa demasiado (máx. {MAX_IMAGE_SIZE_MB}MB). "
                "Intenta tomar la foto con menos resolución o comprimirla."
            )
        return imagen
