from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, ListView, UpdateView

from core.models import Cita, Oferta

from .forms import OfertaForm
from .mixins import StaffRequiredMixin


class DashboardLoginView(LoginView):
    template_name = "dashboard/login.html"
    redirect_authenticated_user = True

    def form_invalid(self, form):
        messages.error(self.request, "Usuario o contraseña incorrectos.")
        return super().form_invalid(form)


class DashboardLogoutView(LogoutView):
    next_page = reverse_lazy("dashboard:login")


class OfertaListView(StaffRequiredMixin, ListView):
    model = Oferta
    template_name = "dashboard/oferta_list.html"
    context_object_name = "ofertas"
    paginate_by = 20
    extra_context = {"seccion_panel": "ofertas"}

    def get_queryset(self):
        qs = Oferta.objects.all()
        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(titulo__icontains=q)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        todas = Oferta.objects.all()
        context["total_ofertas"] = todas.count()
        context["total_activas"] = todas.filter(activa=True).count()
        context["total_neumaticos"] = todas.filter(tipo=Oferta.Tipo.NEUMATICO).count()
        context["total_llantas"] = todas.filter(tipo=Oferta.Tipo.LLANTA).count()
        context["q_actual"] = self.request.GET.get("q", "")
        return context


class OfertaCreateView(StaffRequiredMixin, CreateView):
    model = Oferta
    form_class = OfertaForm
    template_name = "dashboard/oferta_form.html"
    success_url = reverse_lazy("dashboard:oferta_list")
    extra_context = {"seccion_panel": "ofertas"}

    def form_valid(self, form):
        messages.success(self.request, f'La oferta "{form.instance.titulo}" fue creada.')
        return super().form_valid(form)


class OfertaUpdateView(StaffRequiredMixin, UpdateView):
    model = Oferta
    form_class = OfertaForm
    template_name = "dashboard/oferta_form.html"
    success_url = reverse_lazy("dashboard:oferta_list")
    extra_context = {"seccion_panel": "ofertas"}

    def form_valid(self, form):
        messages.success(self.request, f'La oferta "{form.instance.titulo}" fue actualizada.')
        return super().form_valid(form)


class OfertaToggleActivaView(StaffRequiredMixin, View):
    """Muestra u oculta una oferta del sitio con un solo toque, más seguro en
    el celular que un diálogo de confirmación."""

    def post(self, request, pk):
        oferta = get_object_or_404(Oferta, pk=pk)
        oferta.activa = not oferta.activa
        oferta.save(update_fields=["activa", "actualizada"])
        estado = "visible" if oferta.activa else "oculta"
        messages.success(request, f'La oferta "{oferta.titulo}" quedó {estado}.')
        return redirect("dashboard:oferta_list")


class OfertaDeleteView(StaffRequiredMixin, View):
    """Borrado permanente, detrás de un paso de confirmación explícito."""

    def post(self, request, pk):
        oferta = get_object_or_404(Oferta, pk=pk)
        titulo = oferta.titulo
        oferta.delete()
        messages.success(request, f'La oferta "{titulo}" fue eliminada permanentemente.')
        return redirect("dashboard:oferta_list")


class CitaListView(StaffRequiredMixin, ListView):
    model = Cita
    template_name = "dashboard/cita_list.html"
    context_object_name = "citas"
    paginate_by = 30
    extra_context = {"seccion_panel": "citas"}

    def get_queryset(self):
        qs = Cita.objects.all()
        estado = self.request.GET.get("estado")
        if estado in Cita.Estado.values:
            qs = qs.filter(estado=estado)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        hoy = timezone.localdate()
        todas = Cita.objects.all()
        context["total_pendientes"] = todas.filter(estado=Cita.Estado.PENDIENTE).count()
        context["total_hoy"] = todas.filter(
            fecha=hoy, estado=Cita.Estado.CONFIRMADA
        ).count()
        context["total_proximas"] = todas.filter(
            fecha__gte=hoy, estado=Cita.Estado.CONFIRMADA
        ).count()
        context["estado_actual"] = self.request.GET.get("estado", "")
        context["estados"] = Cita.Estado.choices
        return context


class CitaEstadoView(StaffRequiredMixin, View):
    """Confirma o cancela una cita desde el panel."""

    def post(self, request, pk):
        cita = get_object_or_404(Cita, pk=pk)
        nuevo = request.POST.get("estado")
        if nuevo not in Cita.Estado.values:
            messages.error(request, "Estado inválido.")
            return redirect("dashboard:cita_list")
        cita.estado = nuevo
        cita.save(update_fields=["estado"])
        messages.success(
            request, f"La cita de {cita.nombre} quedó como «{cita.get_estado_display()}»."
        )
        return redirect("dashboard:cita_list")


class CitaDeleteView(StaffRequiredMixin, View):
    def post(self, request, pk):
        cita = get_object_or_404(Cita, pk=pk)
        nombre = cita.nombre
        cita.delete()
        messages.success(request, f"Se eliminó la cita de {nombre}.")
        return redirect("dashboard:cita_list")
