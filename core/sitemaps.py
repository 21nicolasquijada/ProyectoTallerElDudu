from datetime import date

from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

# Fecha de última revisión del contenido del sitio. Bumpear a mano cuando cambie
# el copy o la estructura de las páginas (evita un lastmod que se mueve en cada
# rastreo, que Google penaliza como ruido).
CONTENIDO_ACTUALIZADO = date(2026, 8, 31)

# priority / changefreq por vista.
_PAGINAS = {
    "core:home": (1.0, "weekly"),
    "core:servicios": (0.9, "monthly"),
    "core:ubicacion": (0.8, "monthly"),
    "core:agendar": (0.7, "monthly"),
    "core:nosotros": (0.6, "yearly"),
}


class StaticViewSitemap(Sitemap):
    protocol = "http" if settings.DEBUG else "https"
    lastmod = CONTENIDO_ACTUALIZADO

    def items(self):
        return list(_PAGINAS)

    def location(self, item):
        return reverse(item)

    def priority(self, item):
        return _PAGINAS[item][0]

    def changefreq(self, item):
        return _PAGINAS[item][1]
