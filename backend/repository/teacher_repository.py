"""Data access for Teacher accounts.

This module contains ORM access only; authentication decisions live in
services/loginService.
"""
from django.db.models import F

from models.teacher import Teacher


def get_teacher_by_username(username):
    """Return the teacher with ``username`` or None."""
    return Teacher.objects.filter(username=username).first()


def get_teacher_by_id(teacher_id):
    """Return the teacher with the given primary key or None."""
    return Teacher.objects.filter(pk=teacher_id).first()


def increment_token_version(teacher_id):
    """Atomically increment a teacher's token version and return the new value."""
    updated = Teacher.objects.filter(pk=teacher_id).update(
        token_version=F("token_version") + 1
    )
    if not updated:
        return None
    return (
        Teacher.objects.filter(pk=teacher_id)
        .values_list("token_version", flat=True)
        .first()
    )
