from django.urls import path
from . import views
app_name = "challenges"
urlpatterns = [path("", views.listing, name="list"), path("create/", views.create, name="create"), path("<int:pk>/", views.detail, name="detail"), path("<int:pk>/join/", views.join, name="join"), path("<int:pk>/task/<int:task_id>/toggle/", views.toggle, name="toggle")]
