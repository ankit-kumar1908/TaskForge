from django.urls import path
from .views import login_view, logout_view, password_change, password_change_done, password_reset, password_reset_confirm, password_reset_done, password_reset_complete, signup

urlpatterns = [
    path("login/", login_view, name="login"),
    path("signup/", signup, name="signup"),
    path("logout/", logout_view, name="logout"),
    path("password_change/", password_change, name="password_change"),
    path("password_change/done/", password_change_done, name="password_change_done"),
    path("password_reset/", password_reset, name="password_reset"),
    path("password_reset/done/", password_reset_done, name="password_reset_done"),
    path("password_reset/complete/", password_reset_complete, name="password_reset_complete"),
    path("password_reset/<int:account_id>/<str:token>/", password_reset_confirm, name="password_reset_confirm"),
]
