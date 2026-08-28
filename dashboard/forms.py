from django import forms

from catalog.models import Producto

MAX_IMAGE_SIZE_MB = 8


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = [
            "tipo",
            "nombre",
            "marca",
            "medida",
            "precio",
            "precio_oferta",
            "stock_bodega1",
            "stock_bodega2",
            "descripcion",
            "imagen",
            "destacado",
            "activo",
        ]
        widgets = {
            "tipo": forms.Select(attrs={"class": "field-input"}),
            "nombre": forms.TextInput(attrs={"class": "field-input", "placeholder": "Ej: Neumático Aro 15"}),
            "marca": forms.TextInput(attrs={"class": "field-input", "placeholder": "Ej: Bridgestone"}),
            "medida": forms.TextInput(attrs={"class": "field-input", "placeholder": "Ej: 195/65 R15"}),
            "precio": forms.NumberInput(attrs={"class": "field-input", "placeholder": "Ej: 65000", "min": 0}),
            "precio_oferta": forms.NumberInput(attrs={"class": "field-input", "placeholder": "Dejar vacío = sin oferta", "min": 0}),
            "stock_bodega1": forms.NumberInput(attrs={"class": "field-input", "min": 0, "placeholder": "0"}),
            "stock_bodega2": forms.NumberInput(attrs={"class": "field-input", "min": 0, "placeholder": "0"}),
            "descripcion": forms.Textarea(attrs={"class": "field-input", "rows": 4}),
            "imagen": forms.ClearableFileInput(
                attrs={
                    "class": "field-input",
                    "accept": "image/*",
                    "capture": "environment",
                }
            ),
            "destacado": forms.CheckboxInput(
                attrs={"class": "h-5 w-5 rounded border-white/20 text-shop-red focus:ring-shop-gold"}
            ),
            "activo": forms.CheckboxInput(
                attrs={"class": "h-5 w-5 rounded border-white/20 text-shop-red focus:ring-shop-gold"}
            ),
        }

    def clean(self):
        cleaned = super().clean()
        precio = cleaned.get("precio")
        precio_oferta = cleaned.get("precio_oferta")
        if precio_oferta and precio and precio_oferta >= precio:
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
                "Probá sacar la foto con menos resolución o comprimirla."
            )
        return imagen
