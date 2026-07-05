"""Role-based permission helpers for organization management."""
from apps.organizations.models import Organization, OrganizationMembership

MANAGER_ROLES = {OrganizationMembership.Role.OWNER, OrganizationMembership.Role.ADMIN}


def membership_for_user(user, organization: Organization) -> OrganizationMembership | None:
    """Return an active membership for a user in an organization, if one exists."""
    if not user.is_authenticated:
        return None
    return OrganizationMembership.objects.filter(
        organization=organization,
        user=user,
        is_active=True,
    ).first()


def can_manage_members(user, organization: Organization) -> bool:
    """Allow owners and admins to manage organization members."""
    membership = membership_for_user(user, organization)
    return bool(membership and membership.role in MANAGER_ROLES)


def can_change_membership(actor, membership: OrganizationMembership) -> bool:
    """Prevent non-managers and self-demotion/removal through member management views."""
    if membership.user_id == actor.id:
        return False
    return can_manage_members(actor, membership.organization)
