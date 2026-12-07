from django.urls import path

from . import views


app_name = "tasks"


urlpatterns = [
    # Public pages
    path("", views.home, name="home"),
    path("features/", views.marketing_page, {"page": "features"}, name="features"),
    path(
        "how-it-works/",
        views.marketing_page,
        {"page": "how-it-works"},
        name="how_it_works",
    ),
    path("pricing/", views.marketing_page, {"page": "pricing"}, name="pricing"),
    path("about/", views.marketing_page, {"page": "about"}, name="about"),

    # Workspace
    path("dashboard/", views.dashboard, name="dashboard"),
    path("search/", views.search, name="search"),

    # Daily tasks
    path("tasks/", views.daily, name="daily"),
    path("day/<str:day>/", views.daily, name="daily_date"),
    path("task/add/", views.add_task, name="add"),
    path("task/<int:pk>/edit/", views.edit_task, name="edit"),
    path("task/<int:pk>/delete/", views.delete_task, name="delete"),
    path("task/<int:pk>/toggle/", views.toggle_task, name="toggle"),

    # Calendar, progress, and account settings
    path("calendar/", views.calendar_view, name="calendar"),
    path("progress/", views.progress_view, name="progress"),
    path("profile/", views.profile_view, name="profile"),
    path("settings/", views.settings_view, name="settings"),
]
