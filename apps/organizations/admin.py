"""Admin registrations for tenant models."""
from django.contrib import admin

from apps.organizations.models import Organization, OrganizationMembership


class OrganizationMembershipInline(admin.TabularInline):
    model = OrganizationMembership
    extra = 0
    autocomplete_fields = ["user", "invited_by"]


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "owner", "industry", "is_active", "created_at"]
    list_filter = ["is_active", "industry"]
    search_fields = ["name", "slug", "owner__email"]
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ["owner"]
    inlines = [OrganizationMembershipInline]


@admin.register(OrganizationMembership)
class OrganizationMembershipAdmin(admin.ModelAdmin):
    list_display = ["organization", "user", "role", "is_active", "created_at"]
    list_filter = ["role", "is_active"]
    search_fields = ["organization__name", "user__email"]
    autocomplete_fields = ["organization", "user", "invited_by"]
