"""Learner profile/preference business rules for the User Login Module."""
from django.db import transaction

from repository import learner_repository, preference_repository

from . import authorization
from .exceptions import LoginServiceError


def _get_or_create_preference(learner_id):
    """Return a learner's preference, creating defaults if absent."""
    preference = preference_repository.get_preference(learner_id)
    if preference is None:
        preference = preference_repository.create_preference(learner_id)
    return preference


def list_learners(principal):
    """List learners for teacher avatar selection inside an active session.

    Returns:
        tuple: (active_classroom_session, learners)

    Raises:
        LoginServiceError: 403 if the caller is not a teacher or has no active
            classroom session.
    """
    authorization.require_teacher(principal)
    session = authorization.require_active_classroom_session(principal)
    learners = list(learner_repository.list_learners_for_teacher(principal.teacher_id))
    return session, learners


def create_learner(principal, display_name, avatar_key):
    """Create a learner profile owned by the authenticated teacher."""
    authorization.require_teacher(principal)
    display_name = (display_name or "").strip()
    avatar_key = (avatar_key or "").strip()
    if not display_name or not avatar_key:
        raise LoginServiceError(
            "display_name and avatar_key are required.",
            code="invalid_input",
            status_code=400,
        )
    if learner_repository.avatar_key_taken(principal.teacher_id, avatar_key):
        raise LoginServiceError(
            "That avatar is already used by another learner in this classroom.",
            code="avatar_in_use",
            status_code=400,
        )

    with transaction.atomic():
        learner = learner_repository.create_learner(
            teacher_id=principal.teacher_id,
            display_name=display_name,
            avatar_key=avatar_key,
        )
        # Every new learner gets a default preference row immediately.
        preference_repository.create_preference(learner.id)
    return learner


def update_learner(principal, learner_id, changes):
    """Update a teacher's learner profile (display_name and/or avatar_key)."""
    authorization.require_teacher(principal)
    learner = authorization.require_learner_access(principal, learner_id)

    updates = {}
    if "display_name" in changes:
        display_name = (changes["display_name"] or "").strip()
        if not display_name:
            raise LoginServiceError(
                "display_name must not be blank.",
                code="invalid_input",
                status_code=400,
            )
        updates["display_name"] = display_name
    if "avatar_key" in changes:
        avatar_key = (changes["avatar_key"] or "").strip()
        if not avatar_key:
            raise LoginServiceError(
                "avatar_key must not be blank.",
                code="invalid_input",
                status_code=400,
            )
        if learner_repository.avatar_key_taken(
            principal.teacher_id, avatar_key, exclude_learner_id=learner.id
        ):
            raise LoginServiceError(
                "That avatar is already used by another learner in this classroom.",
                code="avatar_in_use",
                status_code=400,
            )
        updates["avatar_key"] = avatar_key

    if not updates:
        raise LoginServiceError(
            "At least one of display_name or avatar_key is required.",
            code="invalid_input",
            status_code=400,
        )
    return learner_repository.update_learner(learner, **updates)


def get_preferences(principal, learner_id):
    """Return a learner and its preferences.

    Teachers may read assigned learners. A child may read only its own learner
    (and only while the classroom session remains active).
    """
    learner = authorization.require_learner_access(principal, learner_id)
    preference = _get_or_create_preference(learner.id)
    return learner, preference


def update_preferences(principal, learner_id, changes):
    """Update a learner's saved preferences; teachers only."""
    authorization.require_teacher(principal)
    learner = authorization.require_learner_access(principal, learner_id)
    allowed_fields = {
        "font_size",
        "high_contrast",
        "speech_enabled",
        "speech_rate",
    }
    updates = {key: value for key, value in changes.items() if key in allowed_fields}
    if not updates:
        raise LoginServiceError(
            "At least one preference field is required.",
            code="invalid_input",
            status_code=400,
        )

    with transaction.atomic():
        preference = preference_repository.get_preference(learner.id)
        if preference is None:
            preference = preference_repository.create_preference(learner.id, **updates)
        else:
            preference = preference_repository.update_preference(preference, **updates)
    return learner, preference
