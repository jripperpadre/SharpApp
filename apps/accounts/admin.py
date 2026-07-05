"""Django admin registration for custom users."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from apps.accounts.models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Admin configuration exposing account metadata."""

    fieldsets = UserAdmin.fieldsets + (
        ("Sharp Sharp Profile", {"fields": ("full_name", "avatar_url", "timezone", "is_email_verified")}),
    )
    list_display = ["username", "email", "full_name", "is_staff", "is_email_verified"]
    search_fields = ["username", "email", "full_name"]
