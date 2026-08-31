"""URL configuration for tallerdudu project (Taller El Dudu)."""

from django.conf import settings
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django.views.static import serve

from core.sitemaps import StaticViewSitemap
from core.views import ManifestView, RobotsTxtView

sitemaps = {
    "static": StaticViewSitemap,
}

urlpatterns = [
    path("", include("core.urls")),
    path("panel/", include("dashboard.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("robots.txt", RobotsTxtView.as_view(), name="robots"),
    path("manifest.webmanifest", ManifestView.as_view(), name="manifest"),
]

# Whitenoise no sirve /media/. Salvo que el hosting lo sirva por Apache/nginx
# (SERVE_MEDIA=False), lo sirve Django, también con DEBUG=False.
if settings.SERVE_MEDIA:
    urlpatterns += [
        re_path(
            r"^media/(?P<path>.*)$",
            serve,
            {"document_root": settings.MEDIA_ROOT},
        ),
    ]
