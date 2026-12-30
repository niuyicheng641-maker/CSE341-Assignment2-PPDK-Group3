"""A completed learning attempt. The client UUID is an idempotency key."""
from django.db import models
from .learner import Learner

CATEGORIES = (
    ("literacy", "Literacy"),
    ("mathematics", "Mathematics"),
    ("cognitive", "Cognitive Skills"),
    ("communication", "Communication"),
    ("daily_living", "Daily Living Skills"),
    ("social", "Social Skills"),
)

class Progress(models.Model):
    completion_id = models.UUIDField(primary_key=True, editable=False)
    learner = models.ForeignKey(Learner, on_delete=models.CASCADE, related_name="progress_records")
    # Member 1 owns the activity catalogue; use its stable external ID until integrated.
    activity_id = models.CharField(max_length=80)
    category = models.CharField(max_length=24, choices=CATEGORIES)
    status = models.CharField(max_length=12, default="completed")
    score = models.PositiveSmallIntegerField()
    duration_seconds = models.PositiveIntegerField()
    completed_at = models.DateTimeField()
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "progress"
        ordering = ["-completed_at", "-completion_id"]
        indexes = [models.Index(fields=["learner", "-completed_at"], name="progress_learner_date_idx")]
        constraints = [
            models.CheckConstraint(condition=models.Q(score__lte=100), name="progress_score_max_100"),
            models.CheckConstraint(condition=models.Q(duration_seconds__lte=86400), name="progress_duration_max_day"),
            models.CheckConstraint(condition=models.Q(status="completed"), name="progress_completed_only"),
            models.CheckConstraint(condition=models.Q(category__in=[c[0] for c in CATEGORIES]), name="progress_category_valid"),
        ]
