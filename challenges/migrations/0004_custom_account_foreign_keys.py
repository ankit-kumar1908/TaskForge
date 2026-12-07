from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("challenges", "0003_challenge_difficulty"),
        ("tasks", "0004_custom_accounts"),
    ]

    operations = [
        migrations.AlterField(
            model_name="challenge",
            name="creator",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="created_challenges", to="tasks.useraccount"),
        ),
        migrations.AlterField(
            model_name="challenge",
            name="participants",
            field=models.ManyToManyField(related_name="joined_challenges", through="challenges.ChallengeParticipant", to="tasks.useraccount"),
        ),
        migrations.AlterField(
            model_name="challengeparticipant",
            name="user",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="tasks.useraccount"),
        ),
        migrations.AlterField(
            model_name="challengetaskcompletion",
            name="user",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="tasks.useraccount"),
        ),
    ]
