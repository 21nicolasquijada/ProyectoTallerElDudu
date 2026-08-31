import json

from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView

from .forms import AgendarCitaForm
from .horario import bloques_por_weekday
from .models import Oferta


class HomeView(TemplateView):
    template_name = "core/home.html"
    extra_context = {
        "meta_title": "Neumáticos y llantas en Viña del Mar",
        "meta_description": (
            "Taller El Dudu: venta de neumáticos y llantas, alineación 3D, balanceo, "
            "frenos y mecánica en Viña del Mar. Asesoría honesta y atención directa "
            "por WhatsApp."
        ),
    }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["ofertas"] = Oferta.objects.filter(activa=True)[:6]
        return context


class ServiciosView(TemplateView):
    template_name = "core/servicios.html"
    extra_context = {
        "meta_title": "Servicios: alineación, balanceo, frenos y mecánica",
        "meta_description": (
            "Alineación 3D, balanceo de ruedas, frenos, simulador de chasis, tren "
            "delantero y trasero, vulcanización y diagnóstico en Viña del Mar."
        ),
        "breadcrumb": "Servicios",
    }


class UbicacionView(TemplateView):
    template_name = "core/ubicacion.html"
    extra_context = {
        "meta_title": "Ubicación y horarios en Viña del Mar",
        "meta_description": (
            "Taller El Dudu está en Arturo Godoy 115, Paradero 5½, Viña del Mar. "
            "Revisa los horarios de atención, el mapa y cómo llegar."
        ),
        "breadcrumb": "Ubicación",
    }


class NosotrosView(TemplateView):
    template_name = "core/nosotros.html"
    extra_context = {
        "meta_title": "Nosotros: el equipo del taller",
        "meta_description": (
            "Conoce al equipo de Taller El Dudu en Viña del Mar: asesoría honesta, "
            "trabajo prolijo y compromiso con la seguridad de tu vehículo."
        ),
        "breadcrumb": "Nosotros",
    }


class AgendarView(CreateView):
    form_class = AgendarCitaForm
    template_name = "core/agendar.html"
    success_url = reverse_lazy("core:agendar_listo")
    extra_context = {
        "meta_title": "Agendar hora",
        "meta_description": (
            "Pide tu hora en Taller El Dudu, Viña del Mar: elige servicio, día y "
            "horario. Te confirmamos por WhatsApp o teléfono."
        ),
        "breadcrumb": "Agendar hora",
    }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Bloques válidos por día de la semana (0 = lunes) para el JS del <select>.
        context["bloques_por_dia"] = json.dumps(
            {
                str(wd): [t.strftime("%H:%M") for t in bloques]
                for wd, bloques in bloques_por_weekday().items()
            }
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, "¡Listo! Recibimos tu solicitud de hora.")
        return super().form_valid(form)


class AgendarListoView(TemplateView):
    template_name = "core/agendar_listo.html"
    extra_context = {
        "meta_title": "Solicitud enviada",
        "meta_description": "Recibimos tu solicitud de hora en Taller El Dudu.",
    }


class RobotsTxtView(TemplateView):
    template_name = "core/robots.txt"
    content_type = "text/plain"


class ManifestView(TemplateView):
    template_name = "core/manifest.webmanifest"
    content_type = "application/manifest+json"
