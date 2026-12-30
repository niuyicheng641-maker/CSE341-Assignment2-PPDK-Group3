from django.db.models import Sum
from models.learning import Activity, Attempt, Reward


def catalog():
    return list(Activity.objects.order_by("code").values())


def activity(code):
    return Activity.objects.filter(pk=code).first()


def save_once(key, **fields):
    return Attempt.objects.get_or_create(pk=key, defaults=fields)


def award(attempt, stars):
    return Reward.objects.get_or_create(attempt=attempt, defaults={"stars": stars})[0].stars


def balance(learner):
    return Reward.objects.filter(attempt__learner_id=learner).aggregate(n=Sum("stars"))["n"] or 0


def history(learner, offset, limit):
    return list(Attempt.objects.filter(learner_id=learner)
                .select_related("activity", "reward")
                .order_by("completed_at", "id")[offset:offset + limit])


def completed_codes(learner):
    return list(Attempt.objects.filter(learner_id=learner).order_by("activity_id")
                .values_list("activity_id", flat=True).distinct())


def record_progress(attempt, duration_seconds):
    """Write the graded result in the same transaction as its reward."""
    from models.progress import Progress, CATEGORIES
    categories = {label: code for code, label in CATEGORIES}
    category = categories.get(attempt.activity.category, "cognitive")
    _, created = Progress.objects.get_or_create(
        completion_id=attempt.pk,
        defaults=dict(learner_id=attempt.learner_id, activity_id=attempt.activity_id,
                      category=category, score=round(100 * attempt.score / attempt.total),
                      completed_at=attempt.completed_at, duration_seconds=duration_seconds),
    )
    return created


def reward_totals(learner_id):
    """One row per awarded activity level, restricted to the authorised learner."""
    return list(Reward.objects.filter(attempt__learner_id=learner_id)
                .order_by("attempt__activity_id").values("attempt__activity_id")
                .annotate(total=Sum("stars")))


def activity_titles():
    return dict(Activity.objects.values_list("code", "title"))
