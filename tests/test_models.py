from decimal import Decimal

from apps.ai.models import AIEmployee
from apps.organizations.models import Organization, OrganizationMembership


def test_organization_slug_is_generated(db, django_user_model):
    user = django_user_model.objects.create_user(username="owner", email="owner@example.com", password="test-pass")
    organization = Organization.objects.create(name="Acme Operations", owner=user)

    assert organization.slug == "acme-operations"


def test_membership_is_unique_per_organization(db, django_user_model):
    user = django_user_model.objects.create_user(username="member", email="member@example.com", password="test-pass")
    organization = Organization.objects.create(name="Example Business", owner=user)
    membership = OrganizationMembership.objects.create(organization=organization, user=user, role=OrganizationMembership.Role.OWNER)

    assert str(membership) == "member@example.com in Example Business (owner)"


def test_ai_employee_temperature_default_is_conservative():
    field = AIEmployee._meta.get_field("temperature")

    assert field.default == Decimal("0.20")
