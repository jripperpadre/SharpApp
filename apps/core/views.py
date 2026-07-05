"""Core views for landing and operational endpoints."""
from django.http import JsonResponse
from django.views.generic import TemplateView


class HomeView(TemplateView):
    """Render the public landing page for the SaaS platform."""

    template_name = "core/home.html"


def health_check(request):
    """Return a lightweight health response for uptime checks."""
    return JsonResponse({"status": "ok", "service": "sharp-sharp-app"})
