from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [("organizations", "0001_initial"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="Workflow", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)), ("name", models.CharField(max_length=120)), ("description", models.TextField(blank=True)), ("trigger_type", models.CharField(max_length=80)), ("definition", models.JSONField(default=dict)), ("is_active", models.BooleanField(default=False)), ("created_by", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="created_workflows", to=settings.AUTH_USER_MODEL)), ("organization", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="workflows", to="organizations.organization"))], options={"ordering": ["name"]}),
        migrations.CreateModel(name="WorkflowRun", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)), ("status", models.CharField(choices=[("pending", "Pending"), ("running", "Running"), ("succeeded", "Succeeded"), ("failed", "Failed"), ("cancelled", "Cancelled")], default="pending", max_length=20)), ("input_payload", models.JSONField(default=dict)), ("output_payload", models.JSONField(blank=True, default=dict)), ("error_message", models.TextField(blank=True)), ("started_at", models.DateTimeField(blank=True, null=True)), ("completed_at", models.DateTimeField(blank=True, null=True)), ("organization", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="workflow_runs", to="organizations.organization")), ("workflow", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="runs", to="automations.workflow"))], options={"ordering": ["-created_at"]}),
        migrations.AddConstraint(model_name="workflow", constraint=models.UniqueConstraint(fields=("organization", "name"), name="unique_org_workflow")),
        migrations.AddIndex(model_name="workflowrun", index=models.Index(fields=["organization", "status"], name="automation_organiz_c2187c_idx")),
    ]
