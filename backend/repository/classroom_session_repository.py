"""Data access for teacher-authorized ClassroomSession records.

This module contains ORM access only; session-lifecycle decisions live in
services/loginService.
"""
from django.utils import timezone

from models.classroom_session import ClassroomSession


def get_active_for_teacher(teacher_id):
    """Return the teacher's single active classroom session or None."""
    return (
        ClassroomSession.objects.filter(teacher_id=teacher_id, is_active=True)
        .order_by("-opened_at")
        .first()
    )


def close_active_for_teacher(teacher_id, closed_at=None):
    """Close every active session for a teacher and return the row count."""
    return ClassroomSession.objects.filter(
        teacher_id=teacher_id, is_active=True
    ).update(is_active=False, closed_at=closed_at or timezone.now())


def create_session(teacher_id):
    """Create and return a new active classroom session for a teacher."""
    return ClassroomSession.objects.create(teacher_id=teacher_id)


def close_session(session, closed_at=None):
    """Close one session object and return it."""
    session.is_active = False
    session.closed_at = closed_at or timezone.now()
    session.save(update_fields=["is_active", "closed_at"])
    return session
