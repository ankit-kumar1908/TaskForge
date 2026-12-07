from django.contrib import admin
from .models import Challenge, ChallengeParticipant, ChallengeTask, ChallengeTaskCompletion

class ChallengeTaskInline(admin.TabularInline):
    model = ChallengeTask
    extra = 1

@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ("name", "challenge_type", "creator", "start_date", "end_date")
    list_filter = ("challenge_type", "start_date")
    search_fields = ("name", "creator__username")
    inlines = [ChallengeTaskInline]

admin.site.register(ChallengeParticipant)
admin.site.register(ChallengeTaskCompletion)
