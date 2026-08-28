from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.db import models
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView, UpdateView

from catalog.models import Producto

from .forms import ProductoForm
from .mixins import StaffRequiredMixin


class DashboardLoginView(LoginView):
    template_name = "dashboard/login.html"
    redirect_authenticated_user = True

    def form_invalid(self, form):
        messages.error(self.request, "Usuario o contraseña incorrectos.")
        return super().form_invalid(form)


class DashboardLogoutView(LogoutView):
    next_page = reverse_lazy("dashboard:login")


class ProductoListView(StaffRequiredMixin, ListView):
    model = Producto
    template_name = "dashboard/producto_list.html"
    context_object_name = "productos"
    paginate_by = 20

    def get_queryset(self):
        qs = Producto.objects.all()
        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(nombre__icontains=q)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        todos = Producto.objects.all()
        context["total_productos"] = todos.count()
        context["total_neumaticos"] = todos.filter(tipo=Producto.Tipo.NEUMATICO).count()
        context["total_llantas"] = todos.filter(tipo=Producto.Tipo.LLANTA).count()
        context["stock_bajo"] = todos.filter(stock__lte=3, activo=True).count()
        context["total_ofertas"] = todos.filter(
            precio_oferta__isnull=False, precio_oferta__lt=models.F("precio")
        ).count()
        context["q_actual"] = self.request.GET.get("q", "")
        return context


class ProductoCreateView(StaffRequiredMixin, CreateView):
    model = Producto
    form_class = ProductoForm
    template_name = "dashboard/producto_form.html"
    success_url = reverse_lazy("dashboard:producto_list")

    def form_valid(self, form):
        messages.success(self.request, f'"{form.instance.nombre}" fue creado.')
        return super().form_valid(form)


class ProductoUpdateView(StaffRequiredMixin, UpdateView):
    model = Producto
    form_class = ProductoForm
    template_name = "dashboard/producto_form.html"
    success_url = reverse_lazy("dashboard:producto_list")

    def form_valid(self, form):
        messages.success(self.request, f'"{form.instance.nombre}" fue actualizado.')
        return super().form_valid(form)


class ProductoToggleActivoView(StaffRequiredMixin, View):
    """Soft-delete: deactivate/reactivate a product with one tap, safer on mobile
    than a hard-delete confirmation dialog."""

    def post(self, request, pk):
        producto = get_object_or_404(Producto, pk=pk)
        producto.activo = not producto.activo
        producto.save(update_fields=["activo"])
        estado = "activado" if producto.activo else "desactivado"
        messages.success(request, f'"{producto.nombre}" fue {estado}.')
        return redirect("dashboard:producto_list")


class ProductoDeleteView(StaffRequiredMixin, View):
    """Permanent delete, kept as a secondary action behind an explicit confirm step."""

    def post(self, request, pk):
        producto = get_object_or_404(Producto, pk=pk)
        nombre = producto.nombre
        producto.delete()
        messages.success(request, f'"{nombre}" fue eliminado permanentemente.')
        return redirect("dashboard:producto_list")


class ProductoOfertarView(StaffRequiredMixin, View):
    """Quick 'put on offer' action from the product list: set (or clear) precio_oferta
    without opening the full edit form."""

    def post(self, request, pk):
        producto = get_object_or_404(Producto, pk=pk)
        raw = (request.POST.get("precio_oferta") or "").strip().replace(".", "")

        if not raw:
            producto.precio_oferta = None
            producto.save(update_fields=["precio_oferta", "actualizado"])
            messages.success(request, f'Se quitó la oferta de "{producto.nombre}".')
            return redirect("dashboard:producto_list")

        try:
            precio_oferta = int(raw)
        except ValueError:
            messages.error(request, "El precio de oferta tiene que ser un número.")
            return redirect("dashboard:producto_list")

        if precio_oferta <= 0 or precio_oferta >= producto.precio:
            messages.error(
                request,
                f'La oferta de "{producto.nombre}" tiene que ser menor al precio normal '
                f"({producto.precio:,}".replace(",", ".") + " CLP).",
            )
            return redirect("dashboard:producto_list")

        producto.precio_oferta = precio_oferta
        producto.save(update_fields=["precio_oferta", "actualizado"])
        messages.success(
            request,
            f'"{producto.nombre}" quedó en oferta a ${precio_oferta:,}'.replace(",", ".")
            + f" ({producto.descuento_pct}% off).",
        )
        return redirect("dashboard:producto_list")
