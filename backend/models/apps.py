"""Django application configuration for the User Login Module models.

The app uses the Python package name ``models`` (matching the Development View)
but the Django app label ``user_login`` so migrations and the custom user model
are addressable as ``user_login.Teacher``.
"""
from importlib import import_module

from django.apps import AppConfig


class LoginModelsConfig(AppConfig):
    """AppConfig for Teacher, Learner, LearnerPreference and ClassroomSession."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "models"
    label = "user_login"
    verbose_name = "User Login Module"

    def import_models(self):
        """Register the model modules without importing them during app load."""
        super().import_models()
        for module_name in (
            "teacher",
            "learner",
            "learner_preference",
            "classroom_session",
            "learning",
            "progress",  # Member 4
        ):
            import_module(f"{self.name}.{module_name}")
