"""Add Member 4 progress records without modifying Member 3's initial schema."""
import django.db.models.deletion
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("user_login", "0001_initial")]
    operations = [
        migrations.CreateModel(
            name="Progress",
            fields=[
                ("completion_id", models.UUIDField(editable=False, primary_key=True, serialize=False)),
                ("activity_id", models.CharField(max_length=80)),
                ("category", models.CharField(choices=[("literacy","Literacy"),("mathematics","Mathematics"),("cognitive","Cognitive Skills"),("communication","Communication"),("daily_living","Daily Living Skills"),("social","Social Skills")], max_length=24)),
                ("status", models.CharField(default="completed", max_length=12)),
                ("score", models.PositiveSmallIntegerField()),
                ("duration_seconds", models.PositiveIntegerField()),
                ("completed_at", models.DateTimeField()),
                ("received_at", models.DateTimeField(auto_now_add=True)),
                ("learner", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="progress_records", to="user_login.learner")),
            ],
            options={
                "db_table": "progress",
                "ordering": ["-completed_at", "-completion_id"],
                "indexes": [models.Index(fields=["learner", "-completed_at"], name="progress_learner_date_idx")],
                "constraints": [
                    models.CheckConstraint(condition=models.Q(score__lte=100), name="progress_score_max_100"),
                    models.CheckConstraint(condition=models.Q(duration_seconds__lte=86400), name="progress_duration_max_day"),
                    models.CheckConstraint(condition=models.Q(status="completed"), name="progress_completed_only"),
                    models.CheckConstraint(condition=models.Q(category__in=["literacy","mathematics","cognitive","communication","daily_living","social"]), name="progress_category_valid"),
                ],
            },
        ),
    ]
