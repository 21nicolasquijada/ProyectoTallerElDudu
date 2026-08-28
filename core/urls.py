from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("servicios/", views.ServiciosView.as_view(), name="servicios"),
    path("talleres/", views.TalleresView.as_view(), name="talleres"),
    path("nosotros/", views.NosotrosView.as_view(), name="nosotros"),
]
