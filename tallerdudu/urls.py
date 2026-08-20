"""URL configuration for tallerdudu project (Taller El Dudu)."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from catalog.sitemaps import ProductoSitemap
from core.sitemaps import StaticViewSitemap
from core.views import ManifestView, RobotsTxtView

sitemaps = {
    "static": StaticViewSitemap,
    "productos": ProductoSitemap,
}

urlpatterns = [
    path("", include("core.urls")),
    path("catalogo/", include("catalog.urls")),
    path("panel/", include("dashboard.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("robots.txt", RobotsTxtView.as_view(), name="robots"),
    path("manifest.webmanifest", ManifestView.as_view(), name="manifest"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
