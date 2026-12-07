from datetime import timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower
from django.utils import timezone


def validate_timezone(value):
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError):
        raise ValidationError("Enter a valid timezone.", code="invalid_timezone")


class UserAccount(models.Model):
    class Role(models.TextChoices):
        USER = "user", "User"
        ADMIN = "admin", "Administrator"

    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(max_length=254, blank=True)
    password_hash = models.TextField()
    is_active = models.BooleanField(default=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.USER)
    date_joined = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(Lower("username"), name="tasks_username_ci_unique"),
            models.UniqueConstraint(
                Lower("email"),
                condition=~Q(email=""),
                name="tasks_email_ci_unique",
            ),
            models.CheckConstraint(
                condition=Q(role__in=["user", "admin"]),
                name="tasks_role_valid",
            ),
        ]

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_username(self):
        return self.username

    def __str__(self):
        return self.username


class PasswordResetToken(models.Model):
    TOKEN_LIFETIME = timedelta(hours=1)

    user = models.ForeignKey(
        "tasks.UserAccount",
        on_delete=models.CASCADE,
        related_name="password_reset_tokens",
    )
    token_hash = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["user", "created_at"], name="tasks_reset_user_created_idx")]

    @property
    def expires_at(self):
        if self.created_at is None:
            return None
        return self.created_at + self.TOKEN_LIFETIME

    @property
    def is_expired(self):
        return self.expires_at is None or timezone.now() >= self.expires_at

    @property
    def is_used(self):
        return self.used_at is not None

    @property
    def is_valid(self):
        return not self.is_used and not self.is_expired


class UserProfile(models.Model):
    class Theme(models.TextChoices):
        LIGHT = "light", "Light"
        DARK = "dark", "Dark"

    user = models.OneToOneField(
        "tasks.UserAccount", on_delete=models.CASCADE, related_name="profile"
    )
    full_name = models.CharField(max_length=120, blank=True)
    bio = models.CharField(max_length=240, blank=True)
    timezone = models.CharField(
        max_length=50,
        default="Asia/Kolkata",
        validators=[validate_timezone],
    )
    theme = models.CharField(max_length=8, choices=Theme.choices, default=Theme.LIGHT)
    email_notifications = models.BooleanField(default=True)
    productivity_tips = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(theme__in=["light", "dark"]),
                name="tasks_profile_theme_valid",
            ),
        ]

    def __str__(self):
        return f"{self.user.username}'s profile"


class DailyTask(models.Model):
    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"

    class Category(models.TextChoices):
        LEARNING = "LEARNING", "Learning"
        CODING = "CODING", "Coding"
        PROJECT = "PROJECT", "Project"
        PERSONAL = "PERSONAL", "Personal"
        OTHER = "OTHER", "Other"

    user = models.ForeignKey(
        "tasks.UserAccount", on_delete=models.CASCADE, related_name="daily_tasks"
    )
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=16, choices=Category.choices, default=Category.OTHER)
    priority = models.CharField(max_length=8, choices=Priority.choices, default=Priority.MEDIUM)
    task_time = models.TimeField(null=True, blank=True)
    estimated_minutes = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
    )
    task_date = models.DateField(db_index=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["is_completed", "created_at"]
        indexes = [models.Index(fields=["user", "task_date", "is_completed"])]
        constraints = [
            models.CheckConstraint(
                condition=Q(category__in=["LEARNING", "CODING", "PROJECT", "PERSONAL", "OTHER"]),
                name="tasks_task_category_valid",
            ),
            models.CheckConstraint(
                condition=Q(priority__in=["LOW", "MEDIUM", "HIGH"]),
                name="tasks_task_priority_valid",
            ),
            models.CheckConstraint(
                condition=Q(estimated_minutes__isnull=True)
                | Q(estimated_minutes__gte=1),
                name="tasks_task_estimate_positive",
            ),
        ]

    @property
    def is_today(self):
        return self.task_date == timezone.localdate()

    @property
    def can_complete(self):
        return self.is_today

    def __str__(self):
        return self.title
