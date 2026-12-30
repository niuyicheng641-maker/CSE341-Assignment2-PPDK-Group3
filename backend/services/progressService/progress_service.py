"""Child-scoped progress recording; retries are safe and cannot mutate history."""
from django.utils import timezone
from django.db import transaction
from datetime import timedelta
from models.roles import Role
from models.progress import CATEGORIES
from repository import progress_repository, learning
from services.rewardService.reporting import reward_summary
from services.loginService import authorization
from services.loginService.exceptions import LoginServiceError
from .reward_bridge import award_for_completion

def _error(message, code="invalid_input", status=400):
    return LoginServiceError(message, code=code, status_code=status)

def record_completion(principal, data):
    authorization.require_role(principal, Role.CHILD)
    learner = authorization.require_learner_access(principal, data["learner_id"])
    completed_at = data["completed_at"]
    if completed_at > timezone.now() + timedelta(minutes=5):
        raise _error("Completion time cannot be in the future.")
    # Only the Garden grading endpoint can create a Garden record.
    if learning.activity(data["activity_id"]):
        raise _error("Complete Garden activities through the grading service.")
    fields = {key: data[key] for key in (
        "activity_id", "category", "status", "score", "duration_seconds", "completed_at"
    )}
    with transaction.atomic():
        record, created = progress_repository.get_or_create_completion(
            data["completion_id"], learner.id, fields)
        if not created and (record.learner_id != learner.id or any(
            getattr(record, key) != value for key, value in fields.items()
        )):
            raise _error("Completion ID conflicts with an existing record.", "completion_conflict", 409)
        # The adapter is optional; Member 1 owns the actual reward logic. Call
        # on retries too, so a late-confirmed completion can be reconciled.
        award_for_completion(record)
    return record, created

def summary(data):
    score = data.get("average_score")
    return {
        "completed": data.get("completed", 0),
        "average_score": round(float(score), 1) if score is not None else None,
        "duration_seconds": data.get("duration_seconds") or 0,
        "last_completed_at": data.get("last_completed_at"),
    }

def categories(rows):
    by_category = {row["category"]: row for row in rows}
    return [{"category": key, "label": label, **summary(by_category.get(key, {}))}
            for key, label in CATEGORIES]

def own_progress(principal, limit=100, offset=0):
    authorization.require_role(principal, Role.CHILD)
    learner = authorization.require_learner_access(principal, principal.learner_id)
    return {
        "learner": learner,
        "rewards": reward_summary(learner.id),
        "summary": summary(progress_repository.learner_summary(learner.id)),
        "categories": categories(progress_repository.learner_categories(learner.id)),
        "records": progress_repository.learner_records(learner.id, limit, offset),
        "limit": limit, "offset": offset,
    }
