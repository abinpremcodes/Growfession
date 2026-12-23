
from django.urls import path
from django.contrib.auth import views as auth_views

from . import views


urlpatterns = [
    path(
    "logout/",
    auth_views.LogoutView.as_view(next_page="login"),
    name="logout",),
    
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),

    path(
        "developer/profile/",
        views.developer_profile_view,
        name="developer_profile",
    ),

    path(
        "developers/<str:username>/",
        views.public_developer_profile_view,
        name="public_developer_profile",
    ),
]
