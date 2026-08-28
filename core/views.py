from django.db.models import F
from django.views.generic import TemplateView

from catalog.models import Producto


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["destacados"] = Producto.objects.filter(activo=True, destacado=True)[:6]
        context["ofertas"] = Producto.objects.filter(
            activo=True,
            precio_oferta__isnull=False,
            precio_oferta__lt=F("precio"),
        )[:6]
        return context


class ServiciosView(TemplateView):
    template_name = "core/servicios.html"


class TalleresView(TemplateView):
    template_name = "core/talleres.html"


class NosotrosView(TemplateView):
    template_name = "core/nosotros.html"


class RobotsTxtView(TemplateView):
    template_name = "core/robots.txt"
    content_type = "text/plain"


class ManifestView(TemplateView):
    template_name = "core/manifest.webmanifest"
    content_type = "application/manifest+json"
