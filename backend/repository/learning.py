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
