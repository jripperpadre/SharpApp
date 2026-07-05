"""Root URL configuration for Sharp Sharp App."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("organizations/", include("apps.organizations.urls")),
    path("dashboard/", include("apps.dashboard.urls")),
    path("ai/", include("apps.ai.urls")),
    path("social/", include("allauth.urls")),
    path("", include("apps.core.urls")),
]
