"""URL routes for public core pages."""
from django.urls import path

from apps.core import views

app_name = "core"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("health/", views.health_check, name="health_check"),
]
