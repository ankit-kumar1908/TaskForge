from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


CREATE_ACCOUNT_TABLE = """
CREATE TABLE IF NOT EXISTS tasks_useraccount (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(150) NOT NULL UNIQUE,
    email VARCHAR(254) NOT NULL DEFAULT '',
    password_hash TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    date_joined TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""
CREATE_ACCOUNT_EMAIL_INDEX = "CREATE INDEX IF NOT EXISTS tasks_useraccount_email_idx ON tasks_useraccount (LOWER(email));"
COPY_LEGACY_ACCOUNTS = """
INSERT INTO tasks_useraccount (id, username, email, password_hash, is_active, date_joined)
SELECT id, username, COALESCE(email, ''), password, is_active, date_joined
FROM auth_user ON CONFLICT (id) DO NOTHING;
"""
RESET_ACCOUNT_SEQUENCE = """
SELECT setval(pg_get_serial_sequence('tasks_useraccount', 'id'), COALESCE(MAX(id), 1), MAX(id) IS NOT NULL)
FROM tasks_useraccount;
"""


class Migration(migrations.Migration):
    dependencies = [
        ("tasks", "0003_profile_and_task_details"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[migrations.RunSQL(CREATE_ACCOUNT_TABLE, migrations.RunSQL.noop)],
            state_operations=[migrations.CreateModel(
                name="UserAccount",
                fields=[
                    ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                    ("username", models.CharField(max_length=150, unique=True)),
                    ("email", models.EmailField(blank=True, max_length=254)),
                    ("password_hash", models.TextField()),
                    ("is_active", models.BooleanField(default=True)),
                    ("date_joined", models.DateTimeField(default=django.utils.timezone.now)),
                ],
            )],
        ),
        migrations.RunSQL(CREATE_ACCOUNT_EMAIL_INDEX, migrations.RunSQL.noop),
        migrations.RunSQL(COPY_LEGACY_ACCOUNTS, migrations.RunSQL.noop),
        migrations.RunSQL(RESET_ACCOUNT_SEQUENCE, migrations.RunSQL.noop),
        migrations.SeparateDatabaseAndState(
            database_operations=[migrations.RunSQL(
                """CREATE TABLE IF NOT EXISTS tasks_passwordresettoken (
                    id BIGSERIAL PRIMARY KEY,
                    user_id BIGINT NOT NULL REFERENCES tasks_useraccount(id) ON DELETE CASCADE,
                    token_hash VARCHAR(64) NOT NULL UNIQUE,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    used_at TIMESTAMPTZ NULL
                );""",
                migrations.RunSQL.noop,
            )],
            state_operations=[migrations.CreateModel(
                name="PasswordResetToken",
                fields=[
                    ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                    ("token_hash", models.CharField(max_length=64, unique=True)),
                    ("created_at", models.DateTimeField(auto_now_add=True)),
                    ("used_at", models.DateTimeField(blank=True, null=True)),
                    ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="password_reset_tokens", to="tasks.useraccount")),
                ],
                options={"indexes": [models.Index(fields=["user", "created_at"], name="tasks_reset_user_created_idx")]},
            )],
        ),
        migrations.RunSQL("CREATE INDEX IF NOT EXISTS tasks_reset_user_created_idx ON tasks_passwordresettoken (user_id, created_at);", migrations.RunSQL.noop),
        migrations.AlterField(model_name="userprofile", name="user", field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="profile", to="tasks.useraccount")),
        migrations.AlterField(model_name="dailytask", name="user", field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="daily_tasks", to="tasks.useraccount")),
    ]
