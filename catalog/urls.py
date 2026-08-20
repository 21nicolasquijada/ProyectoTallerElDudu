from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.ProductoListView.as_view(), name="list"),
    path("<slug:slug>/", views.ProductoDetailView.as_view(), name="detail"),
]
