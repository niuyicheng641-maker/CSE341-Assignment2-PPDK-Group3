"""Data access for Learner profiles.

This module contains ORM access only; ownership/permission decisions live in
services/loginService.
"""
from models.learner import Learner


def list_learners_for_teacher(teacher_id):
    """Return all learners owned by ``teacher_id`` ordered for avatar selection."""
    return Learner.objects.filter(teacher_id=teacher_id).order_by("display_name", "id")


def get_learner_by_id(learner_id):
    """Return the learner with the given primary key or None."""
    return Learner.objects.filter(pk=learner_id).first()


def avatar_key_taken(teacher_id, avatar_key, exclude_learner_id=None):
    """Check whether the teacher already uses ``avatar_key``."""
    queryset = Learner.objects.filter(
        teacher_id=teacher_id, avatar_key=avatar_key
    )
    if exclude_learner_id is not None:
        queryset = queryset.exclude(pk=exclude_learner_id)
    return queryset.exists()


def create_learner(teacher_id, display_name, avatar_key):
    """Create and return a learner owned by ``teacher_id``."""
    return Learner.objects.create(
        teacher_id=teacher_id,
        display_name=display_name,
        avatar_key=avatar_key,
    )


def update_learner(learner, **changes):
    """Persist the supplied fields on ``learner`` and return it."""
    for field, value in changes.items():
        setattr(learner, field, value)
    if changes:
        learner.save(update_fields=list(changes.keys()))
    return learner
