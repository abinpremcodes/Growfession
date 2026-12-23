
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
import requests
from urllib.parse import urlparse

from .forms import RegistrationForm, DeveloperProfileForm
from .models import DeveloperProfile, User
from dashboard.models import Project


def register_view(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Your Growfession account has been created successfully!"
            )
            return redirect("register")

    else:
        form = RegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form},
    )


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")

            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:
                login(request, user)

                messages.success(
                    request,
                    "Welcome back to Growfession!"
                )

                if user.role == "DEVELOPER":
                    return redirect("developer_dashboard")

                elif user.role == "RECRUITER":
                    return redirect("recruiter_dashboard")

                elif user.role == "MENTOR":
                    return redirect("mentor_dashboard")

                return redirect("login")

    else:
        form = AuthenticationForm()

    return render(
        request,
        "accounts/login.html",
        {"form": form},
    )


@login_required
def developer_profile_view(request):

    if request.user.role != "DEVELOPER":
        return HttpResponseForbidden(
            "You are not allowed to access this page."
        )

    profile, created = DeveloperProfile.objects.get_or_create(
        user=request.user
    )

    # Calculate profile completion
    completed_fields = [
        profile.profile_picture,
        profile.headline,
        profile.bio,
        profile.location,
        profile.skills,
        profile.education,
        profile.experience,
        profile.github_url,
        profile.linkedin_url,
        profile.portfolio_url,
    ]

    completed_count = sum(
        bool(field) for field in completed_fields
    )

    profile_completion = int(
        (completed_count / 10) * 100
    )

    if request.method == "POST":
        form = DeveloperProfileForm(
            request.POST,
            request.FILES,
            instance=profile,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Your profile has been updated successfully!"
            )

            return redirect("developer_profile")

    else:
        form = DeveloperProfileForm(instance=profile)

    return render(
        request,
        "accounts/developer_profile.html",
        {
            "form": form,
            "profile": profile,
            "profile_completion": profile_completion,
        },
    )


def public_developer_profile_view(request, username):

    developer = get_object_or_404(
        User,
        username=username,
        role="DEVELOPER",
    )

    profile = get_object_or_404(
        DeveloperProfile,
        user=developer,
        is_public=True,
    )

    skills = [
        skill.strip()
        for skill in profile.skills.split(",")
        if skill.strip()
    ]

    projects = Project.objects.filter(user=developer)

    # Fetch public GitHub repositories
    github_repositories = []

    if profile.github_url:
        try:
            parsed_url = urlparse(profile.github_url)

            github_username = parsed_url.path.strip("/").split("/")[0]

            if (
                parsed_url.netloc.lower() in ["github.com", "www.github.com"]
                and github_username
                and len(github_username) <= 39
                and github_username[0].isalnum()
                and github_username[-1].isalnum()
                and all(
                    char.isalnum() or char == "-"
                    for char in github_username
                )
            ):

                response = requests.get(
                    f"https://api.github.com/users/{github_username}/repos",
                    params={
                        "sort": "updated",
                        "per_page": 6,
                    },
                    headers={
                        "Accept": "application/vnd.github+json",
                    },
                    timeout=5,
                )

                if response.status_code == 200:
                    data = response.json()

                    if isinstance(data, list):
                        github_repositories = data

        except (requests.RequestException, ValueError):
            pass

    return render(
        request,
        "accounts/public_developer_profile.html",
        {
            "developer": developer,
            "profile": profile,
            "skills": skills,
            "projects": projects,
            "github_repositories": github_repositories,
        },
    )


def home_view(request):

    if not request.user.is_authenticated:
        return redirect("login")

    if request.user.role == "DEVELOPER":
        return redirect("developer_dashboard")

    elif request.user.role == "RECRUITER":
        return redirect("recruiter_dashboard")

    elif request.user.role == "MENTOR":
        return redirect("mentor_dashboard")

    return redirect("login")
