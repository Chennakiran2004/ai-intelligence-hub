import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name="GenerationJob", fields=[
        ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
        ("job_type", models.CharField(choices=[("news", "News"), ("research", "Research")], max_length=20)),
        ("status", models.CharField(choices=[("queued", "Queued"), ("running", "Running"), ("completed", "Completed"), ("failed", "Failed")], default="queued", max_length=20)),
        ("input_data", models.JSONField(default=dict)), ("result_id", models.CharField(blank=True, max_length=100)),
        ("celery_task_id", models.CharField(blank=True, max_length=100)), ("error_message", models.CharField(blank=True, max_length=300)),
        ("started_at", models.DateTimeField(blank=True, null=True)), ("completed_at", models.DateTimeField(blank=True, null=True)),
        ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
        ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="generation_jobs", to=settings.AUTH_USER_MODEL)),
    ], options={"indexes": [models.Index(fields=["user", "status", "created_at"], name="jobs_user_status_created_idx"), models.Index(fields=["job_type", "status"], name="jobs_type_status_idx")]})]
