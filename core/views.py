import json

from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView

from .forms import AgendarCitaForm
from .horario import bloques_por_weekday
from .models import Oferta


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["ofertas"] = Oferta.objects.filter(activa=True)[:6]
        return context


class ServiciosView(TemplateView):
    template_name = "core/servicios.html"


class UbicacionView(TemplateView):
    template_name = "core/ubicacion.html"


class NosotrosView(TemplateView):
    template_name = "core/nosotros.html"


class AgendarView(CreateView):
    form_class = AgendarCitaForm
    template_name = "core/agendar.html"
    success_url = reverse_lazy("core:agendar_listo")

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


class RobotsTxtView(TemplateView):
    template_name = "core/robots.txt"
    content_type = "text/plain"


class ManifestView(TemplateView):
    template_name = "core/manifest.webmanifest"
    content_type = "application/manifest+json"
