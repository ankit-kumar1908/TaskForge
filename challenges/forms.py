from django import forms
from .models import Challenge

class ChallengeForm(forms.ModelForm):
    task_plan = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 6, "placeholder": "One task per line. Daily plans assign one task per day; recurring tasks repeat every day."}))
    class Meta:
        model = Challenge
        fields = ("name", "description", "challenge_type", "difficulty", "start_date", "end_date")
        widgets = {"start_date": forms.DateInput(attrs={"type": "date"}), "end_date": forms.DateInput(attrs={"type": "date"}), "description": forms.Textarea(attrs={"rows": 3})}
    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get("start_date"), cleaned.get("end_date")
        if start and end and end < start:
            self.add_error("end_date", "End date must be on or after the start date.")
        lines = [line.strip() for line in cleaned.get("task_plan", "").splitlines() if line.strip()]
        if cleaned.get("challenge_type") == Challenge.Kind.DAILY_PLAN and start and end and len(lines) > (end - start).days + 1:
            self.add_error("task_plan", "A daily plan can have no more than one task per challenge day.")
        return cleaned
