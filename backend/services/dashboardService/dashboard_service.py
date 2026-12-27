"""Teacher-only dashboard and report use cases; never trust browser role hints."""
from repository import learner_repository, progress_repository
from services.loginService import authorization
from services.progressService.progress_service import summary, categories
from .reward_adapter import reward_summary

def dashboard(principal):
    authorization.require_teacher(principal)
    learners = list(learner_repository.list_learners_for_teacher(principal.teacher_id))
    rows = progress_repository.teacher_summaries(principal.teacher_id)
    by_learner = {row["learner_id"]: row for row in rows}
    # Weighted average across attempts, not an average of learner averages.
    total = sum(row["completed"] for row in rows)
    weighted = sum(float(row["average_score"] or 0) * row["completed"] for row in rows)
    return {
        "summary": {
            "learner_count": len(learners), "completed": total,
            "average_score": round(weighted / total, 1) if total else None,
            "duration_seconds": sum(row["duration_seconds"] or 0 for row in rows),
            "last_completed_at": max((row["last_completed_at"] for row in rows), default=None),
        },
        "learners": [{"learner": learner, "summary": summary(by_learner.get(learner.id, {}))}
                     for learner in learners],
        "categories": categories(progress_repository.teacher_categories(principal.teacher_id)),
    }

def learner_report(principal, learner_id, limit=100, offset=0):
    authorization.require_teacher(principal)
    learner = authorization.require_learner_access(principal, learner_id)
    return {
        "learner": learner,
        "summary": summary(progress_repository.learner_summary(learner.id)),
        "categories": categories(progress_repository.learner_categories(learner.id)),
        "records": progress_repository.learner_records(learner.id, limit, offset),
        "limit": limit, "offset": offset,
        "rewards": reward_summary(learner.id),
    }
