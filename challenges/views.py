from django.contrib import messages
from django.db.models import Count, Q
from collections import defaultdict
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from .forms import ChallengeForm
from .models import Challenge, ChallengeParticipant, ChallengeTask, ChallengeTaskCompletion
from tasks.decorators import login_required

def listing(request):
    query = request.GET.get("q", "").strip()
    scope = request.GET.get("scope", "popular")
    today = timezone.localdate()
    challenges = Challenge.objects.exclude(name__startswith="Sample:").annotate(
        task_count=Count("tasks", distinct=True),
        participant_count=Count("participants", distinct=True),
    )
    all_count = Challenge.objects.exclude(name__startswith="Sample:").count()
    if request.user.is_authenticated and scope == "joined":
        challenges = challenges.filter(participants=request.user).order_by("-participant_count", "-created_at", "name")
    elif request.user.is_authenticated and scope == "created":
        challenges = challenges.filter(creator=request.user).order_by("-participant_count", "-created_at", "name")
    elif request.user.is_authenticated and scope == "all":
        challenges = challenges.order_by("-participant_count", "-created_at", "name")
    else:
        scope = "popular"
        challenges = challenges.filter(end_date__gte=today).order_by(
            "-participant_count", "-created_at", "name"
        )
    if query:
        challenges = challenges.filter(Q(name__icontains=query) | Q(description__icontains=query))
    popular_count = min(
        Challenge.objects.exclude(name__startswith="Sample:").filter(end_date__gte=today).count(),
        6,
    )
    if scope == "popular":
        challenges = challenges[:6]

    joined_count = request.user.joined_challenges.exclude(name__startswith="Sample:").count() if request.user.is_authenticated else 0
    created_count = request.user.created_challenges.exclude(name__startswith="Sample:").count() if request.user.is_authenticated else 0
    template_name = "challenges/list.html" if request.user.is_authenticated else "marketing/challenges.html"
    return render(request, template_name, {
        "challenges": challenges,
        "query": query,
        "scope": scope,
        "joined_count": joined_count,
        "created_count": created_count,
        "all_count": all_count,
        "popular_count": popular_count,
    })

@login_required
def create(request):
    form = ChallengeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        challenge = form.save(commit=False)
        challenge.creator = request.user
        challenge.save()
        ChallengeParticipant.objects.get_or_create(challenge=challenge, user=request.user)
        titles = [line.strip() for line in form.cleaned_data["task_plan"].splitlines() if line.strip()]
        for index, title in enumerate(titles, start=1):
            ChallengeTask.objects.create(challenge=challenge, title=title, day_number=index if challenge.challenge_type == Challenge.Kind.DAILY_PLAN else None, order=index)
        messages.success(request, "Your challenge is ready.")
        return redirect("challenges:detail", pk=challenge.pk)
    return render(request, "challenges/create.html", {"form": form})

def detail(request, pk):
    challenge = get_object_or_404(Challenge.objects.prefetch_related("tasks", "participants"), pk=pk)
    selected = parse_date(request.GET.get("date", "")) or timezone.localdate()
    tasks = list(challenge.tasks.all())
    if challenge.challenge_type == Challenge.Kind.DAILY_PLAN:
        day_number = (selected - challenge.start_date).days + 1
        day_tasks = [task for task in tasks if task.day_number == day_number]
    else: day_tasks = tasks
    if request.user.is_authenticated:
        done_ids = set(ChallengeTaskCompletion.objects.filter(
            task__in=day_tasks,
            user=request.user,
            completed_on=selected,
        ).values_list("task_id", flat=True))
        completion_rows = ChallengeTaskCompletion.objects.filter(
            task__challenge=challenge,
            user=request.user,
        ).values_list("completed_on", "task_id")
    else:
        done_ids = set()
        completion_rows = ()
    completions_by_date = defaultdict(set)
    for completed_on, task_id in completion_rows:
        completions_by_date[completed_on].add(task_id)
    days = []
    for offset in range(challenge.duration):
        current = challenge.start_date.fromordinal(challenge.start_date.toordinal() + offset)
        daily_tasks = [task for task in tasks if task.day_number == offset+1] if challenge.challenge_type == Challenge.Kind.DAILY_PLAN else tasks
        count = sum(task.id in completions_by_date[current] for task in daily_tasks)
        days.append({"date": current, "percent": round(count*100/len(daily_tasks)) if daily_tasks else 0})
    done = sum(task.id in done_ids for task in day_tasks); percent = round(done*100/len(day_tasks)) if day_tasks else 0
    day_index = (selected - challenge.start_date).days + 1
    is_participant = challenge.participants.filter(pk=request.user.pk).exists() if request.user.is_authenticated else False
    return render(request, "challenges/detail.html", {
        "challenge": challenge,
        "selected": selected,
        "day_tasks": day_tasks,
        "done_ids": done_ids,
        "days": days,
        "done": done,
        "percent": percent,
        "day_index": day_index,
        "is_participant": is_participant,
        "join_open": timezone.localdate() <= challenge.end_date,
    })

@login_required
def join(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)
    if request.method == "POST":
        if timezone.localdate() > challenge.end_date:
            messages.info(request, "This challenge has ended and is no longer accepting participants.")
        else:
            _, created = ChallengeParticipant.objects.get_or_create(
                challenge=challenge,
                user=request.user,
            )
            if created:
                messages.success(request, "You joined the challenge.")
            else:
                messages.info(request, "You are already part of this challenge.")
    return redirect("challenges:detail", pk=pk)

@login_required
def toggle(request, pk, task_id):
    challenge = get_object_or_404(Challenge, pk=pk, participants=request.user)
    task = get_object_or_404(challenge.tasks, pk=task_id)
    today = timezone.localdate()
    selected = parse_date(request.GET.get("date", "")) or today
    is_scheduled_today = selected == today and challenge.start_date <= today <= challenge.end_date
    if challenge.challenge_type == Challenge.Kind.DAILY_PLAN:
        is_scheduled_today = is_scheduled_today and task.day_number == (today - challenge.start_date).days + 1
    if request.method == "POST" and is_scheduled_today:
        completion, created = ChallengeTaskCompletion.objects.get_or_create(task=task, user=request.user, completed_on=today)
        if not created: completion.delete()
    return redirect(f"/challenges/{pk}/?date={today.isoformat()}")
