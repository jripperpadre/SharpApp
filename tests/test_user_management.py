from django.urls import reverse

from apps.organizations.models import OrganizationMembership
from apps.organizations.services import create_organization


def test_admin_can_add_existing_user_to_organization(client, django_user_model):
    owner = django_user_model.objects.create_user(
        username="member-owner",
        email="member-owner@example.com",
        password="test-pass",
    )
    member = django_user_model.objects.create_user(
        username="new-member",
        email="new-member@example.com",
        password="test-pass",
    )
    organization = create_organization(owner=owner, name="Member Workspace")
    client.force_login(owner)

    response = client.post(
        reverse("organizations:member_add", kwargs={"slug": organization.slug}),
        {"email": member.email, "role": OrganizationMembership.Role.ADMIN},
    )

    membership = OrganizationMembership.objects.get(organization=organization, user=member)
    assert response.status_code == 302
    assert membership.role == OrganizationMembership.Role.ADMIN
    assert membership.is_active is True


def test_non_manager_cannot_open_member_management(client, django_user_model):
    owner = django_user_model.objects.create_user(
        username="role-owner",
        email="role-owner@example.com",
        password="test-pass",
    )
    member = django_user_model.objects.create_user(
        username="role-member",
        email="role-member@example.com",
        password="test-pass",
    )
    organization = create_organization(owner=owner, name="Role Workspace")
    OrganizationMembership.objects.create(
        organization=organization,
        user=member,
        role=OrganizationMembership.Role.MEMBER,
    )
    client.force_login(member)

    response = client.get(reverse("organizations:members", kwargs={"slug": organization.slug}))

    assert response.status_code == 404


def test_manager_can_update_member_role(client, django_user_model):
    owner = django_user_model.objects.create_user(
        username="update-owner",
        email="update-owner@example.com",
        password="test-pass",
    )
    member = django_user_model.objects.create_user(
        username="update-member",
        email="update-member@example.com",
        password="test-pass",
    )
    organization = create_organization(owner=owner, name="Update Workspace")
    membership = OrganizationMembership.objects.create(
        organization=organization,
        user=member,
        role=OrganizationMembership.Role.MEMBER,
    )
    client.force_login(owner)

    response = client.post(
        reverse(
            "organizations:member_role",
            kwargs={"slug": organization.slug, "membership_id": membership.id},
        ),
        {"role": OrganizationMembership.Role.ADMIN},
    )

    membership.refresh_from_db()
    assert response.status_code == 302
    assert membership.role == OrganizationMembership.Role.ADMIN


def test_manager_can_deactivate_member(client, django_user_model):
    owner = django_user_model.objects.create_user(
        username="remove-owner",
        email="remove-owner@example.com",
        password="test-pass",
    )
    member = django_user_model.objects.create_user(
        username="remove-member",
        email="remove-member@example.com",
        password="test-pass",
    )
    organization = create_organization(owner=owner, name="Remove Workspace")
    membership = OrganizationMembership.objects.create(
        organization=organization,
        user=member,
        role=OrganizationMembership.Role.MEMBER,
    )
    client.force_login(owner)

    response = client.post(
        reverse(
            "organizations:member_remove",
            kwargs={"slug": organization.slug, "membership_id": membership.id},
        )
    )

    membership.refresh_from_db()
    assert response.status_code == 302
    assert membership.is_active is False
