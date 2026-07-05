"""Dashboard read models for organization workspaces."""
from dataclasses import dataclass

from apps.ai.models import AIEmployee, AITask
from apps.audit.models import AuditLog
from apps.automations.models import Workflow, WorkflowRun
from apps.knowledge.models import Document, KnowledgeBase
from apps.organizations.models import Organization


@dataclass(frozen=True)
class DashboardMetric:
    """A single metric displayed in the workspace dashboard."""

    label: str
    value: int
    helper: str


@dataclass(frozen=True)
class DashboardSummary:
    """Aggregated tenant dashboard data."""

    metrics: list[DashboardMetric]
    recent_tasks: list[AITask]
    recent_workflow_runs: list[WorkflowRun]
    recent_audit_logs: list[AuditLog]


def build_dashboard_summary(organization: Organization) -> DashboardSummary:
    """Build dashboard counters and recent activity for one organization."""
    metrics = [
        DashboardMetric("AI Employees", AIEmployee.objects.filter(organization=organization, is_active=True).count(), "Active digital teammates"),
        DashboardMetric("Knowledge Bases", KnowledgeBase.objects.filter(organization=organization, is_active=True).count(), "Searchable business context"),
        DashboardMetric("Documents", Document.objects.filter(organization=organization).count(), "Uploaded and processed files"),
        DashboardMetric("Workflows", Workflow.objects.filter(organization=organization).count(), "Automations configured"),
    ]
    return DashboardSummary(
        metrics=metrics,
        recent_tasks=list(AITask.objects.filter(organization=organization).select_related("employee").order_by("-created_at")[:5]),
        recent_workflow_runs=list(WorkflowRun.objects.filter(organization=organization).select_related("workflow").order_by("-created_at")[:5]),
        recent_audit_logs=list(AuditLog.objects.filter(organization=organization).select_related("actor").order_by("-created_at")[:5]),
    )
