from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from challenges.models import (
    Challenge,
    ChallengeParticipant,
    ChallengeTask,
    ChallengeTaskCompletion,
)
from tasks.models import DailyTask, UserAccount


class Command(BaseCommand):
    help = "Add sample tasks and a seven-day challenge to a TaskForge account."

    def add_arguments(self, parser):
        parser.add_argument(
            "--username",
            help="Account to seed. If omitted, the command requires exactly one active account.",
        )

    def handle(self, *args, **options):
        username = options["username"]
        if username:
            account = UserAccount.objects.filter(
                username__iexact=username,
                is_active=True,
            ).first()
            if account is None:
                raise CommandError(f"No active TaskForge account found for '{username}'.")
        else:
            accounts = list(UserAccount.objects.filter(is_active=True).order_by("pk")[:2])
            if len(accounts) != 1:
                raise CommandError(
                    "Specify --username because the database does not have exactly one active account."
                )
            account = accounts[0]

        today = timezone.localdate()
        sample_tasks = [
            {
                "title": "Sample: Review yesterday's progress",
                "offset": -1,
                "category": DailyTask.Category.PERSONAL,
                "priority": DailyTask.Priority.LOW,
                "minutes": 10,
                "completed": True,
            },
            {
                "title": "Sample: Plan today's priorities",
                "offset": 0,
                "category": DailyTask.Category.PERSONAL,
                "priority": DailyTask.Priority.HIGH,
                "minutes": 15,
                "completed": True,
            },
            {
                "title": "Sample: Review TaskForge migrations",
                "offset": 0,
                "category": DailyTask.Category.PROJECT,
                "priority": DailyTask.Priority.HIGH,
                "minutes": 30,
                "completed": False,
            },
            {
                "title": "Sample: Take a focused break",
                "offset": 0,
                "category": DailyTask.Category.PERSONAL,
                "priority": DailyTask.Priority.LOW,
                "minutes": 10,
                "completed": False,
            },
            {
                "title": "Sample: Read 20 pages",
                "offset": 0,
                "category": DailyTask.Category.LEARNING,
                "priority": DailyTask.Priority.MEDIUM,
                "minutes": 25,
                "completed": False,
            },
            {
                "title": "Sample: Refine the dashboard",
                "offset": 1,
                "category": DailyTask.Category.PROJECT,
                "priority": DailyTask.Priority.MEDIUM,
                "minutes": 35,
                "completed": False,
            },
            {
                "title": "Sample: Update project notes",
                "offset": 2,
                "category": DailyTask.Category.CODING,
                "priority": DailyTask.Priority.MEDIUM,
                "minutes": 20,
                "completed": False,
            },
            {
                "title": "Sample: Review weekly goals",
                "offset": 6,
                "category": DailyTask.Category.PERSONAL,
                "priority": DailyTask.Priority.LOW,
                "minutes": 15,
                "completed": False,
            },
        ]
        challenge_tasks = [
            "Choose one priority for the day",
            "Spend 25 minutes on focused work",
            "Take a screen-free reset break",
            "Learn or practice something new",
            "Make progress on a personal project",
            "Write down one thing that went well",
            "Review the week and choose a next step",
        ]

        created_tasks = 0
        with transaction.atomic():
            for item in sample_tasks:
                _, created = DailyTask.objects.get_or_create(
                    user=account,
                    title=item["title"],
                    defaults={
                        "task_date": today + timedelta(days=item["offset"]),
                        "category": item["category"],
                        "priority": item["priority"],
                        "estimated_minutes": item["minutes"],
                        "is_completed": item["completed"],
                    },
                )
                created_tasks += int(created)

            challenge, created_challenge = Challenge.objects.get_or_create(
                creator=account,
                name="Sample: 7-Day Focus Sprint",
                defaults={
                    "description": "A week of small, practical steps to build a steady focus habit.",
                    "difficulty": "BEGINNER",
                    "challenge_type": Challenge.Kind.DAILY_PLAN,
                    "start_date": today,
                    "end_date": today + timedelta(days=6),
                },
            )
            ChallengeParticipant.objects.get_or_create(challenge=challenge, user=account)

            for day_number, title in enumerate(challenge_tasks, start=1):
                ChallengeTask.objects.get_or_create(
                    challenge=challenge,
                    day_number=day_number,
                    defaults={"title": title, "order": 1},
                )

            first_day_task = challenge.tasks.filter(day_number=1).first()
            if first_day_task:
                ChallengeTaskCompletion.objects.get_or_create(
                    task=first_day_task,
                    user=account,
                    completed_on=today,
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Added {created_tasks} sample task(s) for {account.username}; "
                f"the sample challenge was {'created' if created_challenge else 'already present'}."
            )
        )
