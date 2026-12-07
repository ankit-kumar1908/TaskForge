from datetime import date, timedelta
from calendar import Calendar as MonthCalendar
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.db import IntegrityError, transaction
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.db.models import Count, Q
from challenges.models import Challenge
from .auth import authenticate_account, hash_password, login_account, logout_account, verify_password
from .decorators import login_required
from .forms import DailyTaskForm, NewPasswordForm, PasswordChangeForm, PasswordResetRequestForm, QuickTaskForm, SignUpForm, TaskForgeAuthenticationForm, UserAccountForm, UserProfileForm
from .models import DailyTask, PasswordResetToken, UserAccount, UserProfile


def safe_parse_date(value):
    if not value:
        return None
    try:
        return parse_date(value)
    except (TypeError, ValueError):
        return None

def login_view(request):
    if request.user.is_authenticated:
        return redirect("tasks:dashboard")
    form = TaskForgeAuthenticationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        account = authenticate_account(form.cleaned_data["identifier"], form.cleaned_data["password"])
        if account:
            login_account(request, account, remember=bool(request.POST.get("remember")))
            destination = request.POST.get("next") or request.GET.get("next") or reverse("tasks:dashboard")
            if not url_has_allowed_host_and_scheme(destination, allowed_hosts={request.get_host()}):
                destination = reverse("tasks:dashboard")
            return redirect(destination)
        form.add_error(None, "Your username/email or password wasn't recognized.")
    return render(request, "registration/login.html", {"form": form, "next": request.GET.get("next", "")})

@login_required
def dashboard(request):
    today = timezone.localdate()
    day_tasks = DailyTask.objects.filter(user=request.user, task_date=today)
    total = day_tasks.count()
    complete = day_tasks.filter(is_completed=True).count()
    summary_rows = DailyTask.objects.filter(user=request.user, task_date__range=(today - timedelta(days=29), today)).values("task_date").annotate(
        total=Count("id"), done=Count("id", filter=Q(is_completed=True)),
    )
    summary_by_date = {row["task_date"]: row for row in summary_rows}
    week = []
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        summary = summary_by_date.get(day, {"total": 0, "done": 0})
        week.append({"date": day, "percent": round(summary["done"] * 100 / summary["total"]) if summary["total"] else 0})
    streak = 0
    for offset in range(30):
        day = today - timedelta(days=offset)
        summary = summary_by_date.get(day, {"total": 0, "done": 0})
        if not summary["total"] or summary["done"] != summary["total"]:
            break
        streak += 1
    challenges = Challenge.objects.filter(participants=request.user).annotate(
        task_count=Count("tasks", distinct=True),
        done_count=Count("tasks", filter=Q(tasks__completions__user=request.user), distinct=True),
    )[:3]
    return render(request, "tasks/dashboard.html", {
        "today": today, "tasks": day_tasks.order_by("is_completed", "created_at")[:5],
        "total": total, "complete": complete,
        "percent": round(complete * 100 / total) if total else 0,
        "week": week, "challenges": challenges, "streak": streak,
    })

def home(request):
    if request.user.is_authenticated:
        return redirect("tasks:dashboard")
    return render(request, "marketing/home.html")

def marketing_page(request, page):
    if page not in {"features", "how-it-works", "pricing", "about"}:
        return redirect("tasks:home")
    return render(request, f"marketing/{page}.html")

@login_required
def search(request):
    query = request.GET.get("q", "").strip()
    tasks = DailyTask.objects.filter(user=request.user).filter(Q(title__icontains=query) | Q(description__icontains=query)) if query else DailyTask.objects.none()
    challenges = Challenge.objects.filter(Q(name__icontains=query) | Q(description__icontains=query)) if query else Challenge.objects.none()
    return render(request, "tasks/search.html", {"query": query, "tasks": tasks[:30], "challenges": challenges[:30]})

def signup(request):
    if request.user.is_authenticated: return redirect("tasks:dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                account = UserAccount.objects.create(
                    username=form.cleaned_data["username"],
                    email=form.cleaned_data["email"],
                    password_hash=hash_password(form.cleaned_data["password1"]),
                    role=UserAccount.Role.USER,
                )
                UserProfile.objects.create(user=account, full_name=form.cleaned_data["full_name"])
        except IntegrityError:
            form.add_error(None, "That username or email is already associated with an account.")
        else:
            login_account(request, account)
            return redirect("tasks:dashboard")
    return render(request, "registration/signup.html", {"form": form})

@require_POST
def logout_view(request):
    logout_account(request)
    return redirect("login")

@login_required
def password_change(request):
    form = PasswordChangeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if not verify_password(form.cleaned_data["current_password"], request.user.password_hash):
            form.add_error("current_password", "Your current password is incorrect.")
        else:
            request.user.password_hash = hash_password(form.cleaned_data["new_password1"])
            request.user.save(update_fields=["password_hash"])
            return redirect("password_change_done")
    return render(request, "registration/password_change_form.html", {"form": form})

@login_required
def password_change_done(request):
    return render(request, "registration/password_change_done.html")

def password_reset(request):
    form = PasswordResetRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        account = UserAccount.objects.filter(email__iexact=form.cleaned_data["email"], is_active=True).first()
        if account:
            import hashlib, secrets
            token = secrets.token_urlsafe(32)
            PasswordResetToken.objects.create(user=account, token_hash=hashlib.sha256(token.encode()).hexdigest())
            reset_path = reverse("password_reset_confirm", kwargs={"account_id": account.pk, "token": token})
            reset_url = request.build_absolute_uri(reset_path)
            subject = "Reset your TaskForge password"
            context = {"reset_url": reset_url, "username": account.username}
            text_body = (
                f"Hi {account.username},\n\n"
                "Use the link below within one hour to reset your TaskForge password:\n\n"
                f"{reset_url}\n\n"
                "If you did not request a reset, you can ignore this email."
            )
            html_body = render_to_string("emails/password_reset.html", context)
            email = EmailMultiAlternatives(
                subject=subject,
                body=text_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[account.email],
            )
            email.attach_alternative(html_body, "text/html")
            email.send()
        return redirect("password_reset_done")
    return render(request, "registration/password_reset_form.html", {"form": form})

def password_reset_done(request):
    return render(request, "registration/password_reset_done.html")

def password_reset_confirm(request, account_id, token):
    import hashlib
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    reset = PasswordResetToken.objects.select_related("user").filter(
        user_id=account_id,
        token_hash=token_hash,
        used_at__isnull=True,
        created_at__gte=timezone.now() - PasswordResetToken.TOKEN_LIFETIME,
        user__is_active=True,
    ).first()
    if not reset or not reset.is_valid:
        return render(request, "registration/password_reset_confirm.html", {"validlink": False})
    form = NewPasswordForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            reset = PasswordResetToken.objects.select_for_update().select_related("user").filter(
                pk=reset.pk,
                used_at__isnull=True,
                user__is_active=True,
            ).first()
            if not reset or not reset.is_valid:
                return render(request, "registration/password_reset_confirm.html", {"validlink": False})
            reset.user.password_hash = hash_password(form.cleaned_data["new_password1"])
            reset.user.save(update_fields=["password_hash"])
            reset.used_at = timezone.now()
            reset.save(update_fields=["used_at"])
        return redirect("password_reset_complete")
    return render(request, "registration/password_reset_confirm.html", {"form": form, "validlink": True})

def password_reset_complete(request):
    return render(request, "registration/password_reset_complete.html")

@login_required
def daily(request, day=None):
    selected = safe_parse_date(day) if day else timezone.localdate()
    if selected is None: return redirect("tasks:daily")
    query = request.GET.get("q", "").strip()
    tasks = DailyTask.objects.filter(user=request.user, task_date=selected)
    if query:
        tasks = tasks.filter(Q(title__icontains=query) | Q(description__icontains=query))
    form = QuickTaskForm()
    if request.method == "POST":
        form = QuickTaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False); task.user = request.user; task.task_date = selected; task.save()
            messages.success(request, "Task added to your day."); return redirect("tasks:daily_date", day=selected.isoformat())
    total = tasks.count(); complete = tasks.filter(is_completed=True).count()
    sidebar_dates = [selected + timedelta(days=offset) for offset in range(-3, 4)]
    return render(request, "tasks/daily.html", {"tasks": tasks, "selected": selected, "previous": selected-timedelta(days=1), "next": selected+timedelta(days=1), "dates": sidebar_dates, "form": form, "total": total, "complete": complete, "percent": round(complete*100/total) if total else 0, "query": query})

@login_required
@require_POST
def toggle_task(request, pk):
    task = get_object_or_404(DailyTask, pk=pk, user=request.user)
    if task.can_complete:
        task.is_completed = not task.is_completed
        task.save(update_fields=["is_completed", "updated_at"])
    return redirect("tasks:daily_date", day=task.task_date.isoformat())

@login_required
def add_task(request):
    initial_date = safe_parse_date(request.GET.get("date", "")) or timezone.localdate()
    form = DailyTaskForm(request.POST or None, initial={"task_date": initial_date})
    if request.method == "POST" and form.is_valid():
        task = form.save(commit=False)
        task.user = request.user
        task.save()
        messages.success(request, "Task created.")
        return redirect("tasks:daily_date", day=task.task_date.isoformat())
    return render(request, "tasks/task_form.html", {"form": form, "heading": "Create daily task", "task": None})

@login_required
def edit_task(request, pk):
    task = get_object_or_404(DailyTask, pk=pk, user=request.user)
    form = DailyTaskForm(request.POST or None, instance=task)
    if request.method == "POST" and form.is_valid(): form.save(); messages.success(request, "Task updated."); return redirect("tasks:daily_date", day=task.task_date.isoformat())
    return render(request, "tasks/task_form.html", {"form": form, "task": task, "heading": "Edit task"})

@login_required
@require_POST
def delete_task(request, pk):
    task = get_object_or_404(DailyTask, pk=pk, user=request.user); day = task.task_date
    task.delete()
    messages.success(request, "Task deleted.")
    return redirect("tasks:daily_date", day=day.isoformat())

@login_required
def calendar_view(request):
    today = timezone.localdate()
    month_value = request.GET.get("month", today.strftime("%Y-%m"))
    try:
        month_start = date.fromisoformat(month_value + "-01")
    except ValueError:
        month_start = today.replace(day=1)
    month_days = MonthCalendar(firstweekday=0).monthdatescalendar(month_start.year, month_start.month)
    first_day = month_days[0][0]
    last_day = month_days[-1][-1]
    tasks = DailyTask.objects.filter(user=request.user, task_date__range=(first_day, last_day))
    progress = {}
    for task in tasks:
        item = progress.setdefault(task.task_date, [0, 0])
        item[0] += int(task.is_completed)
        item[1] += 1
    weeks = [[{"date": day, "percent": round(progress.get(day, [0, 0])[0] * 100 / progress[day][1]) if day in progress else 0, "in_month": day.month == month_start.month} for day in week] for week in month_days]
    selected = safe_parse_date(request.GET.get("date", "")) or today
    selected_tasks = DailyTask.objects.filter(user=request.user, task_date=selected)
    selected_count = selected_tasks.count()
    selected_complete = selected_tasks.filter(is_completed=True).count()
    return render(request, "tasks/calendar.html", {"month": month_start, "weeks": weeks, "selected": selected, "selected_tasks": selected_tasks, "selected_count": selected_count, "selected_complete": selected_complete, "selected_percent": round(selected_complete * 100 / selected_count) if selected_count else 0, "previous_month": (month_start.replace(day=1) - timedelta(days=1)).strftime("%Y-%m"), "next_month": (month_start.replace(day=28) + timedelta(days=4)).replace(day=1).strftime("%Y-%m"), "today": today})

@login_required
def progress_view(request):
    today = timezone.localdate()
    days = []
    for offset in range(13, -1, -1):
        day = today - timedelta(days=offset)
        items = DailyTask.objects.filter(user=request.user, task_date=day)
        total = items.count()
        done = items.filter(is_completed=True).count()
        days.append({"date": day, "total": total, "done": done, "percent": round(done * 100 / total) if total else 0})
    total = DailyTask.objects.filter(user=request.user).count()
    done = DailyTask.objects.filter(user=request.user, is_completed=True).count()
    return render(request, "tasks/progress.html", {"days": days, "total": total, "done": done, "rate": round(done * 100 / total) if total else 0})

@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    task_count = DailyTask.objects.filter(user=request.user).count()
    complete_count = DailyTask.objects.filter(user=request.user, is_completed=True).count()
    return render(request, "tasks/profile.html", {"profile": profile, "task_count": task_count, "complete_count": complete_count, "completion_rate": round(complete_count * 100 / task_count) if task_count else 0, "challenge_count": request.user.joined_challenges.count()})

@login_required
def settings_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    account_form = UserAccountForm(request.POST or None, instance=request.user)
    profile_form = UserProfileForm(request.POST or None, instance=profile)
    if request.method == "POST":
        account_valid = account_form.is_valid()
        profile_valid = profile_form.is_valid()
        if account_valid and profile_valid:
            account_form.save(); profile_form.save()
            messages.success(request, "Your settings have been saved.")
            return redirect("tasks:settings")
    return render(request, "tasks/settings.html", {"account_form": account_form, "profile_form": profile_form})
