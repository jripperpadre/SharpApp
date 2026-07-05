"""Organization management routes."""
from django.urls import path

from apps.organizations import views

app_name = "organizations"

urlpatterns = [
    path("", views.OrganizationListView.as_view(), name="list"),
    path("new/", views.OrganizationCreateView.as_view(), name="create"),
    path("<slug:slug>/", views.OrganizationDetailView.as_view(), name="detail"),
    path("<slug:slug>/settings/", views.OrganizationUpdateView.as_view(), name="settings"),
    path("<slug:slug>/members/", views.OrganizationMemberListView.as_view(), name="members"),
    path("<slug:slug>/members/add/", views.OrganizationMemberAddView.as_view(), name="member_add"),
    path("<slug:slug>/members/<int:membership_id>/role/", views.OrganizationMemberRoleUpdateView.as_view(), name="member_role"),
    path("<slug:slug>/members/<int:membership_id>/remove/", views.OrganizationMemberDeactivateView.as_view(), name="member_remove"),
    path("<slug:slug>/switch/", views.OrganizationSwitchView.as_view(), name="switch"),
]
