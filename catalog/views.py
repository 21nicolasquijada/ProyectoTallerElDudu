from django.db.models import Q
from django.views.generic import DetailView, ListView

from .models import Producto


class ProductoListView(ListView):
    model = Producto
    template_name = "catalog/catalogo_list.html"
    context_object_name = "productos"
    paginate_by = 12

    def get_queryset(self):
        qs = Producto.objects.filter(activo=True)

        tipo = self.request.GET.get("tipo")
        if tipo in Producto.Tipo.values:
            qs = qs.filter(tipo=tipo)

        marca = self.request.GET.get("marca")
        if marca:
            qs = qs.filter(marca__iexact=marca)

        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(
                Q(nombre__icontains=q)
                | Q(marca__icontains=q)
                | Q(medida__icontains=q)
                | Q(descripcion__icontains=q)
            )

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["tipos"] = Producto.Tipo.choices
        context["marcas"] = (
            Producto.objects.filter(activo=True)
            .order_by("marca")
            .values_list("marca", flat=True)
            .distinct()
        )
        context["tipo_actual"] = self.request.GET.get("tipo", "")
        context["marca_actual"] = self.request.GET.get("marca", "")
        context["q_actual"] = self.request.GET.get("q", "")

        # Faceted/paginated views shouldn't compete with the clean /catalogo/
        # URL for search rankings — tell crawlers not to index these variants
        # but still follow links so nothing gets orphaned.
        has_filters = any([context["tipo_actual"], context["marca_actual"], context["q_actual"]])
        is_paginated_beyond_first = self.request.GET.get("page", "1") != "1"
        context["noindex"] = has_filters or is_paginated_beyond_first
        return context


class ProductoDetailView(DetailView):
    model = Producto
    template_name = "catalog/producto_detail.html"
    context_object_name = "producto"

    def get_queryset(self):
        return Producto.objects.filter(activo=True)
