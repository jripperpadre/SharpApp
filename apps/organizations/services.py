"""Write-side services for organization workflows."""
from django.db import transaction

from apps.accounts.models import User
from apps.organizations.models import Organization, OrganizationMembership


@transaction.atomic
def create_organization(*, owner: User, name: str, industry: str = "", website: str = "", default_timezone: str = "UTC") -> Organization:
    """Create an organization and assign the creator as owner member."""
    organization = Organization.objects.create(
        owner=owner,
        name=name,
        industry=industry,
        website=website,
        default_timezone=default_timezone,
    )
    OrganizationMembership.objects.create(
        organization=organization,
        user=owner,
        role=OrganizationMembership.Role.OWNER,
    )
    return organization

@transaction.atomic
def add_existing_user_to_organization(*, organization: Organization, email: str, role: str, invited_by: User) -> OrganizationMembership:
    """Add or reactivate an existing platform user as an organization member."""
    user = User.objects.get(email__iexact=email)
    membership, _ = OrganizationMembership.objects.update_or_create(
        organization=organization,
        user=user,
        defaults={"role": role, "is_active": True, "invited_by": invited_by},
    )
    return membership


@transaction.atomic
def update_member_role(*, membership: OrganizationMembership, role: str) -> OrganizationMembership:
    """Change a member's role."""
    membership.role = role
    membership.save(update_fields=["role", "updated_at"])
    return membership


@transaction.atomic
def deactivate_membership(*, membership: OrganizationMembership) -> OrganizationMembership:
    """Deactivate a membership without deleting historical tenant links."""
    membership.is_active = False
    membership.save(update_fields=["is_active", "updated_at"])
    return membership
