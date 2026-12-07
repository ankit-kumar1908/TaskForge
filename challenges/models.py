from django.db import models
from django.db.models import Q

class Challenge(models.Model):
    class Kind(models.TextChoices):
        DAILY_PLAN = "DAILY_PLAN", "Daily plan"
        RECURRING = "RECURRING", "Recurring"
    creator = models.ForeignKey("tasks.UserAccount", on_delete=models.CASCADE, related_name="created_challenges")
    participants = models.ManyToManyField("tasks.UserAccount", through="ChallengeParticipant", related_name="joined_challenges")
    name = models.CharField(max_length=140)
    description = models.TextField(blank=True)
    difficulty = models.CharField(max_length=12, choices=[("BEGINNER", "Beginner"), ("INTERMEDIATE", "Intermediate"), ("ADVANCED", "Advanced")], default="INTERMEDIATE")
    challenge_type = models.CharField(max_length=12, choices=Kind.choices)
    start_date = models.DateField()
    end_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["start_date", "name"]
        constraints = [models.CheckConstraint(condition=Q(end_date__gte=models.F("start_date")), name="challenge_end_after_start")]
    def __str__(self): return self.name
    @property
    def duration(self): return (self.end_date - self.start_date).days + 1

class ChallengeParticipant(models.Model):
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE)
    user = models.ForeignKey("tasks.UserAccount", on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["challenge", "user"], name="unique_challenge_participant")]

class ChallengeTask(models.Model):
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    day_number = models.PositiveIntegerField(null=True, blank=True)
    order = models.PositiveIntegerField(default=0)
    class Meta:
        ordering = ["day_number", "order", "id"]
        constraints = [models.CheckConstraint(condition=Q(day_number__isnull=True) | Q(day_number__gte=1), name="challenge_day_positive")]
    def __str__(self): return self.title

class ChallengeTaskCompletion(models.Model):
    task = models.ForeignKey(ChallengeTask, on_delete=models.CASCADE, related_name="completions")
    user = models.ForeignKey("tasks.UserAccount", on_delete=models.CASCADE)
    completed_on = models.DateField(db_index=True)
    completed_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["task", "user", "completed_on"], name="unique_task_completion_per_day")]
