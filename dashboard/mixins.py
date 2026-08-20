from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Restrict a view to staff users, redirecting anonymous users to /panel/login/."""

    login_url = reverse_lazy("dashboard:login")

    def test_func(self):
        return self.request.user.is_staff
