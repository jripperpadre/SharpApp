from decimal import Decimal

from django.urls import reverse

from apps.ai.models import AIEmployee, AIProvider, AITask
from apps.dashboard.selectors import build_dashboard_summary
from apps.knowledge.models import KnowledgeBase
from apps.organizations.services import create_organization


def test_dashboard_redirects_users_without_organizations(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="dash-empty",
        email="dash-empty@example.com",
        password="test-pass",
    )
    client.force_login(user)

    response = client.get(reverse("dashboard:home"))

    assert response.status_code == 302
    assert response.url == reverse("organizations:create")


def test_dashboard_renders_active_organization(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="dash-owner",
        email="dash-owner@example.com",
        password="test-pass",
    )
    organization = create_organization(owner=user, name="Dashboard Workspace")
    client.force_login(user)

    response = client.get(reverse("dashboard:home"))

    assert response.status_code == 200
    assert b"Dashboard Workspace" in response.content
    assert client.session["active_organization_id"] == organization.pk


def test_dashboard_summary_counts_tenant_resources(db, django_user_model):
    user = django_user_model.objects.create_user(
        username="dash-data",
        email="dash-data@example.com",
        password="test-pass",
    )
    organization = create_organization(owner=user, name="Metrics Workspace")
    provider = AIProvider.objects.create(
        organization=organization,
        provider=AIProvider.Provider.OPENAI,
        display_name="OpenAI Primary",
        encrypted_api_key="encrypted-key",
        default_model="gpt-4.1-mini",
    )
    employee = AIEmployee.objects.create(
        organization=organization,
        provider=provider,
        name="Support Bot",
        employee_type=AIEmployee.EmployeeType.CUSTOMER_SUPPORT,
        system_instructions="Help customers with approved knowledge.",
        model_name="gpt-4.1-mini",
        temperature=Decimal("0.20"),
    )
    AITask.objects.create(
        organization=organization,
        employee=employee,
        requested_by=user,
        title="Answer ticket",
    )
    KnowledgeBase.objects.create(organization=organization, name="Support KB")

    summary = build_dashboard_summary(organization)
    metric_values = {metric.label: metric.value for metric in summary.metrics}

    assert metric_values["AI Employees"] == 1
    assert metric_values["Knowledge Bases"] == 1
    assert summary.recent_tasks[0].title == "Answer ticket"
