from django.urls import reverse

from apps.organizations.models import Organization, OrganizationMembership
from apps.organizations.selectors import organizations_for_user, user_can_access_organization
from apps.organizations.services import create_organization


def test_create_organization_service_creates_owner_membership(db, django_user_model):
    owner = django_user_model.objects.create_user(
        username="owner2",
        email="owner2@example.com",
        password="test-pass",
    )

    organization = create_organization(owner=owner, name="Sharp Ops", industry="Services")

    membership = OrganizationMembership.objects.get(organization=organization, user=owner)
    assert organization.slug == "sharp-ops"
    assert membership.role == OrganizationMembership.Role.OWNER


def test_organizations_for_user_only_returns_memberships(db, django_user_model):
    owner = django_user_model.objects.create_user(
        username="owner3",
        email="owner3@example.com",
        password="test-pass",
    )
    outsider = django_user_model.objects.create_user(
        username="outsider",
        email="outsider@example.com",
        password="test-pass",
    )
    organization = create_organization(owner=owner, name="Private Tenant")

    assert list(organizations_for_user(owner)) == [organization]
    assert list(organizations_for_user(outsider)) == []
    assert user_can_access_organization(owner, organization) is True
    assert user_can_access_organization(outsider, organization) is False


def test_authenticated_user_can_create_organization(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="creator",
        email="creator@example.com",
        password="test-pass",
    )
    client.force_login(user)

    response = client.post(
        reverse("organizations:create"),
        {
            "name": "Client Success Team",
            "industry": "Consulting",
            "website": "https://example.com",
            "default_timezone": "UTC",
        },
    )

    organization = Organization.objects.get(name="Client Success Team")
    assert response.status_code == 302
    assert response.url == reverse("organizations:detail", kwargs={"slug": organization.slug})
    assert client.session["active_organization_id"] == organization.pk


def test_user_cannot_view_another_organization(client, django_user_model):
    owner = django_user_model.objects.create_user(
        username="tenant-owner",
        email="tenant-owner@example.com",
        password="test-pass",
    )
    outsider = django_user_model.objects.create_user(
        username="tenant-outsider",
        email="tenant-outsider@example.com",
        password="test-pass",
    )
    organization = create_organization(owner=owner, name="Locked Workspace")
    client.force_login(outsider)

    response = client.get(reverse("organizations:detail", kwargs={"slug": organization.slug}))

    assert response.status_code == 404
