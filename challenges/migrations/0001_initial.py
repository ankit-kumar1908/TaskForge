from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="Challenge", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("name", models.CharField(max_length=140)), ("description", models.TextField(blank=True)), ("challenge_type", models.CharField(choices=[("DAILY_PLAN", "Daily plan"), ("RECURRING", "Recurring")], max_length=12)), ("start_date", models.DateField()), ("end_date", models.DateField()), ("created_at", models.DateTimeField(auto_now_add=True)), ("creator", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="created_challenges", to=settings.AUTH_USER_MODEL))], options={"ordering": ["start_date", "name"]}),
        migrations.CreateModel(name="ChallengeParticipant", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("joined_at", models.DateTimeField(auto_now_add=True)), ("challenge", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="challenges.challenge")), ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel(name="ChallengeTask", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("title", models.CharField(max_length=180)), ("description", models.TextField(blank=True)), ("day_number", models.PositiveIntegerField(blank=True, null=True)), ("order", models.PositiveIntegerField(default=0)), ("challenge", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="tasks", to="challenges.challenge"))], options={"ordering": ["day_number", "order", "id"]}),
        migrations.CreateModel(name="ChallengeTaskCompletion", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("completed_on", models.DateField(db_index=True)), ("completed_at", models.DateTimeField(auto_now_add=True)), ("task", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="completions", to="challenges.challengetask")), ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL))]),
        migrations.AddConstraint(model_name="challenge", constraint=models.CheckConstraint(condition=models.Q(("end_date__gte", models.F("start_date"))), name="challenge_end_after_start")),
        migrations.AddConstraint(model_name="challengeparticipant", constraint=models.UniqueConstraint(fields=("challenge", "user"), name="unique_challenge_participant")),
        migrations.AddConstraint(model_name="challengetask", constraint=models.CheckConstraint(condition=models.Q(("day_number__isnull", True), ("day_number__gte", 1), _connector="OR"), name="challenge_day_positive")),
        migrations.AddConstraint(model_name="challengetaskcompletion", constraint=models.UniqueConstraint(fields=("task", "user", "completed_on"), name="unique_task_completion_per_day")),
    ]
