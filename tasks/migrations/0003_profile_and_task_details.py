from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("tasks", "0002_rename_tasks_daily_user_id_35f35d_idx_tasks_daily_user_id_ede255_idx"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="UserProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("full_name", models.CharField(blank=True, max_length=120)),
                ("bio", models.CharField(blank=True, max_length=240)),
                ("timezone", models.CharField(default="Asia/Kolkata", max_length=50)),
                ("theme", models.CharField(choices=[("light", "Light"), ("dark", "Dark")], default="light", max_length=8)),
                ("email_notifications", models.BooleanField(default=True)),
                ("productivity_tips", models.BooleanField(default=True)),
                ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="profile", to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.AddField(model_name="dailytask", name="category", field=models.CharField(choices=[("LEARNING", "Learning"), ("CODING", "Coding"), ("PROJECT", "Project"), ("PERSONAL", "Personal"), ("OTHER", "Other")], default="OTHER", max_length=16)),
        migrations.AddField(model_name="dailytask", name="priority", field=models.CharField(choices=[("LOW", "Low"), ("MEDIUM", "Medium"), ("HIGH", "High")], default="MEDIUM", max_length=8)),
        migrations.AddField(model_name="dailytask", name="task_time", field=models.TimeField(blank=True, null=True)),
        migrations.AddField(model_name="dailytask", name="estimated_minutes", field=models.PositiveSmallIntegerField(blank=True, null=True)),
    ]
