"""Template context helpers for tenant navigation."""
from apps.organizations.selectors import organizations_for_user


def active_organization(request):
    """Expose accessible organizations and the session-selected tenant."""
    if not request.user.is_authenticated:
        return {"available_organizations": [], "active_organization": None}

    organizations = list(organizations_for_user(request.user))
    active_id = request.session.get("active_organization_id")
    active = next((organization for organization in organizations if organization.pk == active_id), None)
    if active is None and organizations:
        active = organizations[0]
    return {"available_organizations": organizations, "active_organization": active}
