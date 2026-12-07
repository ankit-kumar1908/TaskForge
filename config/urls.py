from django.contrib import admin
from django.urls import include, path

urlpatterns = [path("admin/", admin.site.urls), path("accounts/", include("tasks.auth_urls")), path("", include("tasks.urls")), path("challenges/", include("challenges.urls"))]
