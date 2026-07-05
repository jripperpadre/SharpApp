"""Views for AI provider integration setup."""
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import ListView
from django.views.generic.edit import FormView

from apps.ai.forms import AIProviderForm
from apps.ai.models import AIProvider
from apps.organizations.permissions import can_manage_members
from apps.organizations.selectors import organizations_for_user


class AIProviderListView(LoginRequiredMixin, ListView):
    """List configured AI providers for the active organization."""

    template_name = "ai/provider_list.html"
    context_object_name = "providers"

    def dispatch(self, request, *args, **kwargs):
        organizations = list(organizations_for_user(request.user))
        if not organizations:
            return redirect("organizations:create")
        active_id = request.session.get("active_organization_id")
        self.organization = next((org for org in organizations if org.pk == active_id), organizations[0])
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return AIProvider.objects.filter(organization=self.organization).order_by("provider", "display_name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["organization"] = self.organization
        return context


class AIProviderCreateView(LoginRequiredMixin, FormView):
    """Create an encrypted provider credential for the active organization."""

    form_class = AIProviderForm
    template_name = "ai/provider_form.html"

    def dispatch(self, request, *args, **kwargs):
        organizations = list(organizations_for_user(request.user))
        if not organizations:
            return redirect("organizations:create")
        active_id = request.session.get("active_organization_id")
        self.organization = next((org for org in organizations if org.pk == active_id), organizations[0])
        if not can_manage_members(request.user, self.organization):
            raise Http404("Organization not found.")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        provider = form.save(commit=False)
        provider.organization = self.organization
        provider.save()
        messages.success(self.request, f"{provider.display_name} was connected.")
        return redirect("ai:providers")

    def get_success_url(self):
        return reverse("ai:providers")
