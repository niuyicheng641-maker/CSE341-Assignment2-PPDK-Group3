"""Learner profile model.

A learner always belongs to exactly one teacher. The teacher authorizes the
classroom session and then selects one of their learners by avatar.
"""
from django.conf import settings
from django.db import models


class Learner(models.Model):
    """A child learner profile owned by a teacher."""

    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="learners",
    )
    display_name = models.CharField(max_length=120)
    # Stable reference to the avatar asset chosen by the teacher (not a credential).
    avatar_key = models.CharField(max_length=64)

    class Meta:
        db_table = "learner"
        ordering = ["display_name", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["teacher", "avatar_key"],
                name="unique_avatar_key_per_teacher",
            )
        ]

    def __str__(self):
        return f"{self.display_name} ({self.avatar_key})"
