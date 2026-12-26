from django.db import models


class Activity(models.Model):
    code = models.SlugField(primary_key=True)
    category = models.CharField(max_length=50)
    title = models.CharField(max_length=80)
    icon = models.CharField(max_length=20)
    steps = models.JSONField()


class Attempt(models.Model):
    id = models.UUIDField(primary_key=True)
    learner = models.ForeignKey("user_login.Learner", on_delete=models.CASCADE)
    activity = models.ForeignKey(Activity, on_delete=models.PROTECT)
    answers = models.JSONField()
    score = models.PositiveSmallIntegerField()
    total = models.PositiveSmallIntegerField()
    completed_at = models.DateTimeField(auto_now_add=True)


class Reward(models.Model):
    attempt = models.OneToOneField(Attempt, on_delete=models.CASCADE)
    stars = models.PositiveSmallIntegerField()
