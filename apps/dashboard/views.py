"""Tenant dashboard views."""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.views.generic import TemplateView

from apps.dashboard.selectors import build_dashboard_summary
from apps.organizations.selectors import organizations_for_user


class DashboardView(LoginRequiredMixin, TemplateView):
    """Display the active organization's operational dashboard."""

    template_name = "dashboard/dashboard.html"

    def dispatch(self, request, *args, **kwargs):
        organizations = list(organizations_for_user(request.user))
        if not organizations:
            return redirect("organizations:create")
        active_id = request.session.get("active_organization_id")
        self.organization = next((org for org in organizations if org.pk == active_id), organizations[0])
        request.session["active_organization_id"] = self.organization.pk
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["organization"] = self.organization
        context["summary"] = build_dashboard_summary(self.organization)
        return context
