from django.db import transaction
from rest_framework.exceptions import NotFound, ValidationError, PermissionDenied
from repository import learning
from services.rewardService.rules import allocate
from services.loginService.authorization import require_active_classroom_session


def child(principal):
    if principal.role != "child" or not principal.learner_id:
        raise PermissionDenied()
    require_active_classroom_session(principal)
    return principal.learner_id


def catalog(principal):
    learner = child(principal)
    return dict(activities=learning.catalog(), stars=learning.balance(learner),
                completed=learning.completed_codes(learner))


def grade(steps, answers):
    if not steps or len(steps) != len(answers):
        raise ValidationError("Complete all steps.")
    score = 0
    for step, history in zip(steps, answers):
        correct = step["correct"]
        if (not history or history[-1] != correct or correct in history[:-1]
                or any(type(i) is not int or not 0 <= i < len(step["choices"]) for i in history)):
            raise ValidationError("Invalid answer sequence.")
        score += len(history) == 1
    return score


@transaction.atomic
def complete(principal, attempt_id, activity_id, answers, learner_id, duration_seconds=0):
    learner = child(principal)
    if learner != learner_id:
        raise PermissionDenied()
    exercise = learning.activity(activity_id)
    if not exercise:
        raise NotFound()
    score = grade(exercise.steps, answers)
    attempt, created = learning.save_once(
        attempt_id, learner_id=learner, activity=exercise,
        answers=answers, score=score, total=len(answers))
    if attempt.learner_id != learner or attempt.activity_id != activity_id or attempt.answers != answers:
        raise ValidationError("Attempt ID already used.")
    stars = allocate(attempt)
    if created and not learning.record_progress(attempt, duration_seconds):
        # A pre-existing result must not be reassigned. Roll back the award and attempt.
        raise ValidationError("This completion ID belongs to a different record.")
    return dict(attempt_id=str(attempt.pk), learner_id=learner, activity_id=activity_id,
                category=exercise.category, status="completed", score=score,
                steps_completed=attempt.total, total=attempt.total, stars=stars,
                balance=learning.balance(learner), created=created,
                completed_at=attempt.completed_at.isoformat())


def history(principal, offset):
    learner = child(principal)
    records = learning.history(learner, offset, 51)
    return {"results": [
        dict(attempt_id=str(row.pk), learner_id=learner, activity_id=row.activity_id,
             category=row.activity.category, status="completed", score=row.score,
             total=row.total, steps_completed=row.total, stars=row.reward.stars,
             completed_at=row.completed_at.isoformat())
        for row in records[:50]],
        "next_offset": offset + 50 if len(records) > 50 else None}
