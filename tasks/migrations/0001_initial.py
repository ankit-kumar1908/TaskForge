from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="DailyTask", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("title", models.CharField(max_length=180)), ("description", models.TextField(blank=True)), ("task_date", models.DateField(db_index=True)), ("is_completed", models.BooleanField(default=False)), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)), ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="daily_tasks", to=settings.AUTH_USER_MODEL))], options={"ordering": ["is_completed", "created_at"]}),
        migrations.AddIndex(model_name="dailytask", index=models.Index(fields=["user", "task_date", "is_completed"], name="tasks_daily_user_id_35f35d_idx")),
    ]
