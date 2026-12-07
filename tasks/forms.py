from django import forms

from .models import DailyTask, UserAccount, UserProfile


class SignUpForm(forms.Form):
    full_name = forms.CharField(max_length=120, label="Full name")
    username = forms.RegexField(
        regex=r"^[\w.@+-]+$", max_length=150,
        error_messages={"invalid": "Use letters, numbers, and . @ + - _ only."},
    )
    email = forms.EmailField(required=True)
    password1 = forms.CharField(min_length=8, max_length=256, widget=forms.PasswordInput)
    password2 = forms.CharField(min_length=8, max_length=256, widget=forms.PasswordInput, label="Confirm password")

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if UserAccount.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("That username is already in use.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if UserAccount.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        cleaned = super().clean()
        password1, password2 = cleaned.get("password1"), cleaned.get("password2")
        if password1 and password2 and password1 != password2:
            self.add_error("password2", "The passwords do not match.")
        return cleaned


class TaskForgeAuthenticationForm(forms.Form):
    identifier = forms.CharField(label="Username or email", widget=forms.TextInput(attrs={"autofocus": True, "placeholder": "Username or email address"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "Enter your password"}))


class PasswordChangeForm(forms.Form):
    current_password = forms.CharField(widget=forms.PasswordInput)
    new_password1 = forms.CharField(min_length=8, max_length=256, widget=forms.PasswordInput, label="New password")
    new_password2 = forms.CharField(min_length=8, max_length=256, widget=forms.PasswordInput, label="Confirm new password")
    def clean(self):
        cleaned = super().clean()
        if cleaned.get("new_password1") and cleaned.get("new_password2") and cleaned["new_password1"] != cleaned["new_password2"]:
            self.add_error("new_password2", "The passwords do not match.")
        return cleaned


class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField(label="Account email")


class NewPasswordForm(forms.Form):
    new_password1 = forms.CharField(min_length=8, max_length=256, widget=forms.PasswordInput, label="New password")
    new_password2 = forms.CharField(min_length=8, max_length=256, widget=forms.PasswordInput, label="Confirm new password")
    def clean(self):
        cleaned = super().clean()
        if cleaned.get("new_password1") and cleaned.get("new_password2") and cleaned["new_password1"] != cleaned["new_password2"]:
            self.add_error("new_password2", "The passwords do not match.")
        return cleaned


class DailyTaskForm(forms.ModelForm):
    class Meta:
        model = DailyTask
        fields = ("title", "description", "task_date", "category", "priority", "task_time", "estimated_minutes")
        widgets = {"title": forms.TextInput(attrs={"placeholder": "What needs your attention?"}), "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Add more details about this task (optional)"}), "task_date": forms.DateInput(attrs={"type": "date"}), "task_time": forms.TimeInput(attrs={"type": "time"}), "estimated_minutes": forms.NumberInput(attrs={"min": "1", "placeholder": "e.g. 30"})}


class QuickTaskForm(forms.ModelForm):
    class Meta:
        model = DailyTask
        fields = ("title", "description")
        widgets = {"title": forms.TextInput(attrs={"placeholder": "What needs your attention?"}), "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Add a note (optional)"})}


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ("full_name", "bio", "timezone", "theme", "email_notifications", "productivity_tips")


class UserAccountForm(forms.ModelForm):
    class Meta:
        model = UserAccount
        fields = ("username", "email")
    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if UserAccount.objects.filter(username__iexact=username).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("That username is already in use.")
        return username
    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip()
        if email and UserAccount.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email
