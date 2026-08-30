from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="dashboard:oferta_list"), name="index"),
    path("login/", views.DashboardLoginView.as_view(), name="login"),
    path("logout/", views.DashboardLogoutView.as_view(), name="logout"),
    path("ofertas/", views.OfertaListView.as_view(), name="oferta_list"),
    path("ofertas/nueva/", views.OfertaCreateView.as_view(), name="oferta_create"),
    path("ofertas/<int:pk>/editar/", views.OfertaUpdateView.as_view(), name="oferta_update"),
    path(
        "ofertas/<int:pk>/estado/",
        views.OfertaToggleActivaView.as_view(),
        name="oferta_toggle_activa",
    ),
    path("ofertas/<int:pk>/eliminar/", views.OfertaDeleteView.as_view(), name="oferta_delete"),
    path("citas/", views.CitaListView.as_view(), name="cita_list"),
    path("citas/<int:pk>/estado/", views.CitaEstadoView.as_view(), name="cita_estado"),
    path("citas/<int:pk>/eliminar/", views.CitaDeleteView.as_view(), name="cita_delete"),
]
