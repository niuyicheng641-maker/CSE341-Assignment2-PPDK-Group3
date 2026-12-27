"""Saved accessibility/interaction preferences for one learner."""
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from .learner import Learner


class LearnerPreference(models.Model):
    """Per-learner preferences loaded when the avatar is selected."""

    learner = models.OneToOneField(
        Learner,
        on_delete=models.CASCADE,
        related_name="preference",
    )
    font_size = models.PositiveSmallIntegerField(
        default=16,
        validators=[MinValueValidator(12), MaxValueValidator(32)],
    )
    high_contrast = models.BooleanField(default=False)
    speech_enabled = models.BooleanField(default=True)
    speech_rate = models.PositiveSmallIntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )

    class Meta:
        db_table = "learner_preference"
        verbose_name = "learner preference"
        verbose_name_plural = "learner preferences"

    def __str__(self):
        return f"Preferences for {self.learner.display_name}"
