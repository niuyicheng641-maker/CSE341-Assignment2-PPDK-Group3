"""URL routes for the User Login Module.

Paths match Assignment 2's API list. No trailing slash is expected by the
frontend and documentation; cache-busted frontend builds use these exact paths.
"""
from django.urls import include, path

from .auth_controller import (
    CloseClassroomSessionView,
    CurrentSessionView,
    LearnerSessionView,
    LogoutView,
    OpenClassroomSessionView,
    TeacherLoginView,
    TokenRefreshView,
)
from .learner_controller import (
    LearnerDetailView,
    LearnerListView,
    LearnerPreferenceView,
)

urlpatterns = [
    path("", include("routes_controller.member4_urls")),  # Member 4
    path(
        "auth/teacher-login",
        TeacherLoginView.as_view(),
        name="teacher-login",
    ),
    path(
        "auth/token-refresh",
        TokenRefreshView.as_view(),
        name="token-refresh",
    ),
    path("auth/logout", LogoutView.as_view(), name="logout"),
    path(
        "auth/open-classroom-session",
        OpenClassroomSessionView.as_view(),
        name="open-classroom-session",
    ),
    path(
        "auth/close-classroom-session",
        CloseClassroomSessionView.as_view(),
        name="close-classroom-session",
    ),
    path(
        "auth/current-session",
        CurrentSessionView.as_view(),
        name="current-session",
    ),
    path(
        "auth/learner-session",
        LearnerSessionView.as_view(),
        name="learner-session",
    ),
    path("learner", LearnerListView.as_view(), name="learner-list"),
    path(
        "learner/<int:learner_id>",
        LearnerDetailView.as_view(),
        name="learner-detail",
    ),
    path(
        "learner/<int:learner_id>/preferences",
        LearnerPreferenceView.as_view(),
        name="learner-preferences",
    ),
]
