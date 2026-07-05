from decimal import Decimal

import pytest

from apps.ai.crypto import decrypt_api_key, encrypt_api_key
from apps.ai.models import AIEmployee, AIProvider, AITask
from apps.ai.providers import adapter_for_provider
from apps.ai.services import create_ai_task, run_ai_task
from apps.organizations.services import create_organization


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


@pytest.fixture
def ai_employee(db, django_user_model):
    user = django_user_model.objects.create_user(
        username="ai-owner",
        email="ai-owner@example.com",
        password="test-pass",
    )
    organization = create_organization(owner=user, name="AI Workspace")
    provider = AIProvider.objects.create(
        organization=organization,
        provider=AIProvider.Provider.OPENAI,
        display_name="OpenAI Primary",
        encrypted_api_key=encrypt_api_key("secret-key"),
        default_model="gpt-4.1-mini",
    )
    employee = AIEmployee.objects.create(
        organization=organization,
        provider=provider,
        name="Support Agent",
        employee_type=AIEmployee.EmployeeType.CUSTOMER_SUPPORT,
        system_instructions="Answer with company policy.",
        model_name="gpt-4.1-mini",
        temperature=Decimal("0.20"),
    )
    return user, organization, employee


def test_api_key_encryption_round_trip(settings):
    settings.AI_PROVIDER_ENCRYPTION_KEY = ""

    encrypted = encrypt_api_key("plain-secret")

    assert encrypted != "plain-secret"
    assert decrypt_api_key(encrypted) == "plain-secret"


def test_openai_adapter_normalizes_response(monkeypatch, ai_employee):
    _, _, employee = ai_employee
    captured = {}

    def fake_post(url, *, headers, json, timeout):
        captured["url"] = url
        captured["headers"] = headers
        captured["json"] = json
        captured["timeout"] = timeout
        return FakeResponse({"output_text": "Done", "id": "resp_123"})

    monkeypatch.setattr("apps.ai.providers.httpx.post", fake_post)

    response = adapter_for_provider(employee.provider).generate(employee=employee, prompt="Help me")

    assert response.text == "Done"
    assert captured["url"] == "https://api.openai.com/v1/responses"
    assert captured["headers"]["Authorization"] == "Bearer secret-key"
    assert captured["json"]["instructions"] == "Answer with company policy."


def test_run_ai_task_marks_task_completed(monkeypatch, ai_employee):
    user, organization, employee = ai_employee
    task = create_ai_task(
        organization=organization,
        employee=employee,
        requested_by=user,
        title="Resolve ticket",
        prompt="What is the refund policy?",
    )

    monkeypatch.setattr(
        "apps.ai.providers.httpx.post",
        lambda *args, **kwargs: FakeResponse({"output_text": "Refunds take 5 days."}),
    )

    completed = run_ai_task(task)

    assert completed.status == AITask.Status.COMPLETED
    assert completed.output_payload["text"] == "Refunds take 5 days."
    assert completed.completed_at is not None


def test_run_ai_task_marks_task_failed(monkeypatch, ai_employee):
    user, organization, employee = ai_employee
    task = create_ai_task(
        organization=organization,
        employee=employee,
        requested_by=user,
        title="Resolve ticket",
        prompt="Help",
    )

    def failing_post(*args, **kwargs):
        raise RuntimeError("network down")

    monkeypatch.setattr("apps.ai.providers.httpx.post", failing_post)

    failed = run_ai_task(task)

    assert failed.status == AITask.Status.FAILED
    assert "network down" in failed.error_message
