from django.contrib import admin
from .models import DailyTask, UserProfile

@admin.register(DailyTask)
class DailyTaskAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "task_date", "is_completed")
    list_filter = ("task_date", "is_completed")
    search_fields = ("title", "user__username")

admin.site.register(UserProfile)
