"""Application services for AI task execution."""
from django.db import transaction
from django.utils import timezone

from apps.ai.models import AIEmployee, AITask
from apps.ai.providers import adapter_for_provider
from apps.organizations.models import Organization


@transaction.atomic
def create_ai_task(*, organization: Organization, employee: AIEmployee, requested_by, title: str, prompt: str) -> AITask:
    """Create a queued AI task for an organization employee."""
    return AITask.objects.create(
        organization=organization,
        employee=employee,
        requested_by=requested_by,
        title=title,
        input_payload={"prompt": prompt},
    )


@transaction.atomic
def run_ai_task(task: AITask) -> AITask:
    """Execute a queued task against its configured AI provider."""
    task.status = AITask.Status.RUNNING
    task.started_at = timezone.now()
    task.save(update_fields=["status", "started_at", "updated_at"])

    try:
        prompt = task.input_payload.get("prompt", "")
        response = adapter_for_provider(task.employee.provider).generate(employee=task.employee, prompt=prompt)
    except Exception as exc:
        task.status = AITask.Status.FAILED
        task.error_message = str(exc)
        task.completed_at = timezone.now()
        task.save(update_fields=["status", "error_message", "completed_at", "updated_at"])
        return task

    task.status = AITask.Status.COMPLETED
    task.output_payload = {"text": response.text, "raw": response.raw}
    task.completed_at = timezone.now()
    task.save(update_fields=["status", "output_payload", "completed_at", "updated_at"])
    return task
