"""ORM operations only. Authorization and validation belong to the services."""
from django.db.models import Avg, Count, Sum, Max, OuterRef, Subquery
from models.learning import Activity, Reward
from models.progress import Progress

def get_or_create_completion(completion_id, learner_id, fields):
    # Django get_or_create uses the database uniqueness constraint and retries
    # the lookup on a competing insert. Never overwrite an accepted attempt.
    return Progress.objects.get_or_create(
        completion_id=completion_id, defaults={"learner_id": learner_id, **fields}
    )

def learner_summary(learner_id):
    return Progress.objects.filter(learner_id=learner_id).aggregate(
        completed=Count("completion_id"), average_score=Avg("score"),
        duration_seconds=Sum("duration_seconds"), last_completed_at=Max("completed_at")
    )

def learner_categories(learner_id):
    return list(Progress.objects.filter(learner_id=learner_id).order_by("category")
                .values("category").annotate(completed=Count("completion_id"),
                average_score=Avg("score"), duration_seconds=Sum("duration_seconds")))

def learner_records(learner_id, limit=100, offset=0):
    title = Activity.objects.filter(code=OuterRef("activity_id")).values("title")
    stars = Reward.objects.filter(attempt_id=OuterRef("completion_id"),
                                  attempt__learner_id=learner_id).values("stars")
    return list(Progress.objects.filter(learner_id=learner_id).annotate(
        activity_title=Subquery(title[:1]), stars=Subquery(stars[:1])
    )[offset:offset+limit])

def teacher_summaries(teacher_id):
    return list(Progress.objects.filter(learner__teacher_id=teacher_id).order_by("learner_id")
                .values("learner_id").annotate(completed=Count("completion_id"),
                average_score=Avg("score"), duration_seconds=Sum("duration_seconds"),
                last_completed_at=Max("completed_at")))

def teacher_categories(teacher_id):
    return list(Progress.objects.filter(learner__teacher_id=teacher_id).order_by("category")
                .values("category").annotate(completed=Count("completion_id"),
                average_score=Avg("score"), duration_seconds=Sum("duration_seconds")))
