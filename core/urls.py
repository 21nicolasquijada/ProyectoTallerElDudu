from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("servicios/", views.ServiciosView.as_view(), name="servicios"),
    path("ubicacion/", views.UbicacionView.as_view(), name="ubicacion"),
    path("nosotros/", views.NosotrosView.as_view(), name="nosotros"),
    path("agendar/", views.AgendarView.as_view(), name="agendar"),
    path("agendar/listo/", views.AgendarListoView.as_view(), name="agendar_listo"),
]
