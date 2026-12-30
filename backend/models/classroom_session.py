"""Teacher-authorized classroom session.

The session is the server-side gate for avatar selection: the avatar itself is
never accepted as a credential. Only one session may be active per teacher.
"""
import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class ClassroomSession(models.Model):
    """A teacher's currently authorized classroom session."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="classroom_sessions",
    )
    opened_at = models.DateTimeField(default=timezone.now)
    closed_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "classroom_session"
        ordering = ["-opened_at"]
        indexes = [
            models.Index(
                fields=["teacher", "is_active"],
                name="clsession_teacher_active_idx",
            )
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["teacher"],
                condition=models.Q(is_active=True),
                name="one_active_classroom_session_per_teacher",
            )
        ]

    def __str__(self):
        state = "active" if self.is_active else "closed"
        return f"Classroom session {self.id} ({state})"
