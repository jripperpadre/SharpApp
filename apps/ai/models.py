"""AI provider, employee, and task execution models."""
from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.organizations.models import Organization, TimeStampedModel


class AIProvider(TimeStampedModel):
    class Provider(models.TextChoices):
        OPENAI = "openai", "OpenAI"
        ANTHROPIC = "anthropic", "Anthropic"
        GOOGLE = "google", "Google Gemini"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="ai_providers")
    provider = models.CharField(max_length=30, choices=Provider.choices)
    display_name = models.CharField(max_length=120)
    encrypted_api_key = models.TextField()
    default_model = models.CharField(max_length=120)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["organization", "provider", "display_name"], name="unique_org_ai_provider"),
        ]

    def __str__(self) -> str:
        return f"{self.display_name} ({self.provider})"


class AIEmployee(TimeStampedModel):
    class EmployeeType(models.TextChoices):
        CUSTOMER_SUPPORT = "customer_support", "Customer Support"
        RECEPTIONIST = "receptionist", "Receptionist"
        SALES_ASSISTANT = "sales_assistant", "Sales Assistant"
        HR_ASSISTANT = "hr_assistant", "HR Assistant"
        ACCOUNTANT = "accountant", "Accountant"
        DOCUMENT_ASSISTANT = "document_assistant", "Document Assistant"
        EMAIL_ASSISTANT = "email_assistant", "Email Assistant"
        MEETING_ASSISTANT = "meeting_assistant", "Meeting Assistant"
        WORKFLOW_AUTOMATION = "workflow_automation", "Workflow Automation"
        REPORT_GENERATOR = "report_generator", "Report Generator"
        ANALYTICS_ASSISTANT = "analytics_assistant", "Analytics Assistant"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="ai_employees")
    provider = models.ForeignKey(AIProvider, on_delete=models.PROTECT, related_name="employees")
    name = models.CharField(max_length=120)
    employee_type = models.CharField(max_length=40, choices=EmployeeType.choices)
    system_instructions = models.TextField()
    model_name = models.CharField(max_length=120)
    temperature = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal("0.20"))
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["organization", "name"], name="unique_org_ai_employee_name"),
        ]
        ordering = ["organization__name", "name"]

    def __str__(self) -> str:
        return self.name


class AITask(TimeStampedModel):
    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="ai_tasks")
    employee = models.ForeignKey(AIEmployee, on_delete=models.CASCADE, related_name="tasks")
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="ai_tasks")
    title = models.CharField(max_length=255)
    input_payload = models.JSONField(default=dict)
    output_payload = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.QUEUED)
    error_message = models.TextField(blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["organization", "status"])]
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title
