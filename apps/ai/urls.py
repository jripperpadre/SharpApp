"""AI integration routes."""
from django.urls import path

from apps.ai import views

app_name = "ai"

urlpatterns = [
    path("providers/", views.AIProviderListView.as_view(), name="providers"),
    path("providers/new/", views.AIProviderCreateView.as_view(), name="provider_create"),
]
