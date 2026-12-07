from django.core.validators import MinValueValidator
from django.db import migrations, models
from django.db.models import Count, Q
from django.db.models.functions import Lower
import django.db.models.functions.text
import django.utils.timezone
import tasks.models


def normalize_legacy_values_and_check_accounts(apps, schema_editor):
    UserAccount = apps.get_model("tasks", "UserAccount")
    UserProfile = apps.get_model("tasks", "UserProfile")
    DailyTask = apps.get_model("tasks", "DailyTask")

    UserAccount.objects.exclude(role__in=["user", "admin"]).update(role="user")
    UserProfile.objects.exclude(theme__in=["light", "dark"]).update(theme="light")
    DailyTask.objects.exclude(
        category__in=["LEARNING", "CODING", "PROJECT", "PERSONAL", "OTHER"]
    ).update(category="OTHER")
    DailyTask.objects.exclude(priority__in=["LOW", "MEDIUM", "HIGH"]).update(priority="MEDIUM")
    DailyTask.objects.filter(estimated_minutes=0).update(estimated_minutes=None)

    duplicate_usernames = (
        UserAccount.objects.annotate(normalized=Lower("username"))
        .values("normalized")
        .annotate(total=Count("pk"))
        .filter(total__gt=1)
    )
    duplicate_emails = (
        UserAccount.objects.exclude(email="")
        .annotate(normalized=Lower("email"))
        .values("normalized")
        .annotate(total=Count("pk"))
        .filter(total__gt=1)
    )
    if duplicate_usernames.exists() or duplicate_emails.exists():
        raise RuntimeError(
            "Cannot add case-insensitive account uniqueness while duplicate usernames "
            "or nonempty email addresses exist. Resolve duplicates, then rerun migrate."
        )


class Migration(migrations.Migration):
    dependencies = [("tasks", "0004_custom_accounts")]

    operations = [
        migrations.AddField(
            model_name="useraccount",
            name="role",
            field=models.CharField(
                choices=[("user", "User"), ("admin", "Administrator")],
                default="user",
                max_length=10,
            ),
        ),
        migrations.RunPython(
            normalize_legacy_values_and_check_accounts,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="userprofile",
            name="timezone",
            field=models.CharField(
                default="Asia/Kolkata",
                max_length=50,
                validators=[tasks.models.validate_timezone],
            ),
        ),
        migrations.AlterField(
            model_name="userprofile",
            name="theme",
            field=models.CharField(
                choices=[("light", "Light"), ("dark", "Dark")],
                default="light",
                max_length=8,
            ),
        ),
        migrations.AlterField(
            model_name="dailytask",
            name="estimated_minutes",
            field=models.PositiveSmallIntegerField(
                blank=True,
                null=True,
                validators=[MinValueValidator(1)],
            ),
        ),
        migrations.AddConstraint(
            model_name="useraccount",
            constraint=models.UniqueConstraint(
                Lower("username"), name="tasks_username_ci_unique"
            ),
        ),
        migrations.AddConstraint(
            model_name="useraccount",
            constraint=models.UniqueConstraint(
                Lower("email"),
                condition=~Q(email=""),
                name="tasks_email_ci_unique",
            ),
        ),
        migrations.AddConstraint(
            model_name="useraccount",
            constraint=models.CheckConstraint(
                condition=Q(role__in=["user", "admin"]),
                name="tasks_role_valid",
            ),
        ),
        migrations.AddConstraint(
            model_name="userprofile",
            constraint=models.CheckConstraint(
                condition=Q(theme__in=["light", "dark"]),
                name="tasks_profile_theme_valid",
            ),
        ),
        migrations.AddConstraint(
            model_name="dailytask",
            constraint=models.CheckConstraint(
                condition=Q(category__in=["LEARNING", "CODING", "PROJECT", "PERSONAL", "OTHER"]),
                name="tasks_task_category_valid",
            ),
        ),
        migrations.AddConstraint(
            model_name="dailytask",
            constraint=models.CheckConstraint(
                condition=Q(priority__in=["LOW", "MEDIUM", "HIGH"]),
                name="tasks_task_priority_valid",
            ),
        ),
        migrations.AddConstraint(
            model_name="dailytask",
            constraint=models.CheckConstraint(
                condition=Q(estimated_minutes__isnull=True)
                | Q(estimated_minutes__gte=1),
                name="tasks_task_estimate_positive",
            ),
        ),
    ]
