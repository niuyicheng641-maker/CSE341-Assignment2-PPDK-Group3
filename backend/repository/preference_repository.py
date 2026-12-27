"""Data access for LearnerPreference records.

This module contains ORM access only; defaulting and authorization decisions
live in services/loginService.
"""
from models.learner_preference import LearnerPreference


def get_preference(learner_id):
    """Return the preference row for a learner or None."""
    return LearnerPreference.objects.filter(learner_id=learner_id).first()


def create_preference(learner_id, **values):
    """Create a preference row for a learner, applying model defaults."""
    return LearnerPreference.objects.create(learner_id=learner_id, **values)


def update_preference(preference, **changes):
    """Persist the supplied fields on a preference row and return it."""
    for field, value in changes.items():
        setattr(preference, field, value)
    if changes:
        preference.save(update_fields=list(changes.keys()))
    return preference
