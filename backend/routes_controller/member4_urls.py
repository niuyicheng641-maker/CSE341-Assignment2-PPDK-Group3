from django.urls import path
from .progress_controller import ProgressCompletionView, OwnProgressView
from .dashboard_controller import DashboardView, LearnerReportView

urlpatterns = [
    path("progress", ProgressCompletionView.as_view(), name="progress-completion"),
    path("progress/me", OwnProgressView.as_view(), name="own-progress"),
    path("dashboard", DashboardView.as_view(), name="teacher-dashboard"),
    path("dashboard/learner/<int:learner_id>/report", LearnerReportView.as_view(), name="learner-report"),
]
