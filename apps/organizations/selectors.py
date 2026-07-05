"""Read-side helpers for organization data access."""
from django.db.models import QuerySet

from apps.accounts.models import User
from apps.organizations.models import Organization


def organizations_for_user(user: User) -> QuerySet[Organization]:
    """Return active organizations where the user has an active membership."""
    if not user.is_authenticated:
        return Organization.objects.none()
    return Organization.objects.filter(memberships__user=user, memberships__is_active=True, is_active=True).distinct()


def user_can_access_organization(user: User, organization: Organization) -> bool:
    """Check if a user belongs to an organization."""
    return organizations_for_user(user).filter(pk=organization.pk).exists()
