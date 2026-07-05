from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [("organizations", "0001_initial"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="AuditLog", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)), ("action", models.CharField(max_length=120)), ("resource_type", models.CharField(max_length=120)), ("resource_id", models.CharField(blank=True, max_length=120)), ("ip_address", models.GenericIPAddressField(blank=True, null=True)), ("user_agent", models.TextField(blank=True)), ("metadata", models.JSONField(blank=True, default=dict)), ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="audit_logs", to=settings.AUTH_USER_MODEL)), ("organization", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="audit_logs", to="organizations.organization"))], options={"ordering": ["-created_at"]}),
        migrations.AddIndex(model_name="auditlog", index=models.Index(fields=["organization", "created_at"], name="audit_audit_organiz_5d31b4_idx")),
        migrations.AddIndex(model_name="auditlog", index=models.Index(fields=["organization", "action"], name="audit_audit_organiz_ea3dc4_idx")),
    ]
