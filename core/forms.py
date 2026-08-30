from datetime import date, datetime, timedelta

from django import forms
from django.utils import timezone

from .context_processors import SERVICIOS
from .horario import (
    ANTICIPACION_MINIMA,
    DIAS_MAX_ADELANTE,
    bloques_para_fecha,
    dentro_del_horario,
    esta_cerrado,
    todos_los_bloques,
)
from .models import Cita

_INPUT = "field-input"


def _servicio_choices():
    opciones = [(s["nombre"], s["nombre"]) for s in SERVICIOS]
    opciones.append(("Otro / no estoy seguro", "Otro / no estoy seguro"))
    return opciones


def _hora_choices():
    return [(t.strftime("%H:%M"), t.strftime("%H:%M")) for t in todos_los_bloques()]


class AgendarCitaForm(forms.ModelForm):
    servicio = forms.ChoiceField(
        label="Servicio que necesitas",
        choices=_servicio_choices,
        widget=forms.Select(attrs={"class": _INPUT}),
    )
    hora = forms.ChoiceField(
        label="Hora",
        choices=_hora_choices,
        widget=forms.Select(attrs={"class": _INPUT}),
    )

    class Meta:
        model = Cita
        fields = ["nombre", "telefono", "servicio", "fecha", "hora", "descripcion"]
        labels = {
            "descripcion": "Cuéntanos tu problema (opcional)",
        }
        widgets = {
            "nombre": forms.TextInput(attrs={"class": _INPUT, "placeholder": "Tu nombre"}),
            "telefono": forms.TextInput(
                attrs={"class": _INPUT, "placeholder": "+56 9 1234 5678", "inputmode": "tel"}
            ),
            "fecha": forms.DateInput(attrs={"class": _INPUT, "type": "date"}),
            "descripcion": forms.Textarea(
                attrs={
                    "class": _INPUT,
                    "rows": 4,
                    "placeholder": "Ej: siento una vibración al frenar sobre los 80 km/h.",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        hoy = timezone.localdate()
        self.fields["fecha"].widget.attrs["min"] = hoy.isoformat()
        self.fields["fecha"].widget.attrs["max"] = (
            hoy + timedelta(days=DIAS_MAX_ADELANTE)
        ).isoformat()

    def clean_fecha(self):
        fecha: date = self.cleaned_data["fecha"]
        hoy = timezone.localdate()
        if fecha < hoy:
            raise forms.ValidationError("La fecha ya pasó. Elige un día a partir de hoy.")
        if fecha > hoy + timedelta(days=DIAS_MAX_ADELANTE):
            raise forms.ValidationError(
                f"Solo se puede agendar con hasta {DIAS_MAX_ADELANTE} días de anticipación."
            )
        if esta_cerrado(fecha):
            raise forms.ValidationError("Ese día el taller está cerrado. Elige otro día.")
        return fecha

    def clean_hora(self):
        valor = self.cleaned_data["hora"]
        try:
            return datetime.strptime(valor, "%H:%M").time()
        except ValueError:
            raise forms.ValidationError("Hora inválida.")

    def clean(self):
        cleaned = super().clean()
        fecha = cleaned.get("fecha")
        hora = cleaned.get("hora")
        if not fecha or not hora:
            return cleaned

        if not dentro_del_horario(fecha, hora):
            bloques = bloques_para_fecha(fecha)
            if bloques:
                rango = f"{bloques[0]:%H:%M} a {bloques[-1]:%H:%M}"
                self.add_error(
                    "hora", f"Ese día atendemos de {rango}. Elige una hora dentro de ese rango."
                )
            else:
                self.add_error("hora", "Ese día el taller está cerrado.")
            return cleaned

        ahora = timezone.localtime().replace(tzinfo=None)
        inicio = datetime.combine(fecha, hora)
        if inicio - ahora < ANTICIPACION_MINIMA:
            horas = int(ANTICIPACION_MINIMA.total_seconds() // 3600)
            self.add_error(
                "hora",
                f"Agenda con al menos {horas} horas de anticipación. Para algo urgente, escríbenos por WhatsApp.",
            )
            return cleaned

        ocupada = (
            Cita.objects.filter(fecha=fecha, hora=hora)
            .exclude(estado=Cita.Estado.CANCELADA)
            .exists()
        )
        if ocupada:
            self.add_error("hora", "Esa hora ya está tomada. Elige otro bloque.")

        return cleaned
