from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("challenges", "0002_challenge_participants")]

    operations = [
        migrations.AddField(
            model_name="challenge",
            name="difficulty",
            field=models.CharField(choices=[("BEGINNER", "Beginner"), ("INTERMEDIATE", "Intermediate"), ("ADVANCED", "Advanced")], default="INTERMEDIATE", max_length=12),
        ),
    ]
