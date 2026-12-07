from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from challenges.models import Challenge, ChallengeTask
from tasks.models import UserAccount


CHALLENGES = [
    {
        "name": "7-Day Focus Sprint",
        "description": "Build a repeatable focus routine with one practical step each day.",
        "difficulty": "BEGINNER",
        "kind": Challenge.Kind.DAILY_PLAN,
        "duration": 7,
        "tasks": [
            "Choose one priority for today",
            "Complete one 25-minute focus block",
            "Clear your workspace before starting",
            "Mute distractions for one focused session",
            "Take a short screen-free reset break",
            "Finish one task you have been putting off",
            "Review your week and plan your next step",
        ],
    },
    {
        "name": "7-Day Morning Reset",
        "description": "Create a calmer start to the day through small, achievable routines.",
        "difficulty": "BEGINNER",
        "kind": Challenge.Kind.DAILY_PLAN,
        "duration": 7,
        "tasks": [
            "Set out what you need for the morning",
            "Start the day with a glass of water",
            "Get five minutes of natural light",
            "Stretch or move for ten minutes",
            "Write down your main intention for today",
            "Keep the first fifteen minutes screen-free",
            "Choose the morning habit you will keep",
        ],
    },
    {
        "name": "7-Day Digital Declutter",
        "description": "Make your digital spaces quieter, clearer, and easier to use.",
        "difficulty": "BEGINNER",
        "kind": Challenge.Kind.DAILY_PLAN,
        "duration": 7,
        "tasks": [
            "Turn off one nonessential notification",
            "Unsubscribe from five emails you do not read",
            "Remove unused apps from your home screen",
            "Organize one folder on your computer",
            "Take a thirty-minute break from scrolling",
            "Clean up one overloaded inbox or list",
            "Choose a simple screen-time boundary",
        ],
    },
    {
        "name": "30-Day Reading Habit",
        "description": "Make steady progress through a book with a short daily reading session.",
        "difficulty": "BEGINNER",
        "kind": Challenge.Kind.RECURRING,
        "duration": 30,
        "tasks": [
            "Read for at least 15 minutes",
            "Keep your book somewhere easy to reach",
            "Write down one idea worth remembering",
        ],
    },
    {
        "name": "21-Day Coding Practice",
        "description": "Build consistency by practicing, experimenting, and reflecting each day.",
        "difficulty": "INTERMEDIATE",
        "kind": Challenge.Kind.RECURRING,
        "duration": 21,
        "tasks": [
            "Spend 20 minutes writing or reading code",
            "Solve one small programming problem",
            "Record one thing you learned",
        ],
    },
    {
        "name": "30-Day Everyday Movement",
        "description": "Add gentle, regular movement to your routine at a pace that works for you.",
        "difficulty": "BEGINNER",
        "kind": Challenge.Kind.RECURRING,
        "duration": 30,
        "tasks": [
            "Move your body for at least 20 minutes",
            "Take a short walk or stretch break",
            "Notice how you feel after moving",
        ],
    },
]


class Command(BaseCommand):
    help = "Seed a public catalog of joinable TaskForge challenges."

    def add_arguments(self, parser):
        parser.add_argument(
            "--username",
            help="Account to own the catalog challenges. If omitted, exactly one active account is required.",
        )

    def handle(self, *args, **options):
        username = options["username"]
        if username:
            creator = UserAccount.objects.filter(
                username__iexact=username,
                is_active=True,
            ).first()
            if creator is None:
                raise CommandError(f"No active TaskForge account found for '{username}'.")
        else:
            accounts = list(UserAccount.objects.filter(is_active=True).order_by("pk")[:2])
            if len(accounts) != 1:
                raise CommandError(
                    "Specify --username because the database does not have exactly one active account."
                )
            creator = accounts[0]

        today = timezone.localdate()
        created_count = 0
        with transaction.atomic():
            for spec in CHALLENGES:
                challenge, created = Challenge.objects.get_or_create(
                    creator=creator,
                    name=spec["name"],
                    defaults={
                        "description": spec["description"],
                        "difficulty": spec["difficulty"],
                        "challenge_type": spec["kind"],
                        "start_date": today,
                        "end_date": today + timedelta(days=spec["duration"] - 1),
                    },
                )
                created_count += int(created)

                # Refresh dates only while a seeded challenge has no participants,
                # so an active challenge is never shifted underneath its members.
                if not created and not challenge.participants.exists():
                    challenge.start_date = today
                    challenge.end_date = today + timedelta(days=spec["duration"] - 1)
                    challenge.save(update_fields=["start_date", "end_date"])

                for order, title in enumerate(spec["tasks"], start=1):
                    day_number = order if spec["kind"] == Challenge.Kind.DAILY_PLAN else None
                    ChallengeTask.objects.get_or_create(
                        challenge=challenge,
                        day_number=day_number,
                        order=order,
                        defaults={"title": title},
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f"Challenge catalog ready for {creator.username}: "
                f"{created_count} challenge(s) created. Existing participants were not changed."
            )
        )
