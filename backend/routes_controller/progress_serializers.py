"""Transport-only validation and serialization for Member 4."""
from rest_framework import serializers
from .serializers import LearnerSerializer

CATEGORY_KEYS = ("literacy", "mathematics", "cognitive", "communication", "daily_living", "social")

class CompletionSerializer(serializers.Serializer):
    completion_id = serializers.UUIDField()
    learner_id = serializers.IntegerField(min_value=1)
    activity_id = serializers.CharField(max_length=80)
    category = serializers.ChoiceField(choices=CATEGORY_KEYS)
    status = serializers.ChoiceField(choices=("completed",), default="completed")
    score = serializers.IntegerField(min_value=0, max_value=100)
    duration_seconds = serializers.IntegerField(min_value=0, max_value=86400)
    completed_at = serializers.DateTimeField()

class RecordSerializer(CompletionSerializer):
    received_at = serializers.DateTimeField(read_only=True)
    activity_title = serializers.CharField(read_only=True, allow_null=True)
    stars = serializers.IntegerField(read_only=True, allow_null=True)

class PageSerializer(serializers.Serializer):
    limit = serializers.IntegerField(min_value=1, max_value=100, default=100)
    offset = serializers.IntegerField(min_value=0, default=0)

class SummarySerializer(serializers.Serializer):
    completed = serializers.IntegerField()
    average_score = serializers.FloatField(allow_null=True)
    duration_seconds = serializers.IntegerField()
    last_completed_at = serializers.DateTimeField(allow_null=True, required=False)

class CategorySerializer(SummarySerializer):
    category = serializers.CharField()
    label = serializers.CharField()

class ReportSerializer(serializers.Serializer):
    learner = LearnerSerializer()
    summary = SummarySerializer()
    categories = CategorySerializer(many=True)
    records = RecordSerializer(many=True)
    limit = serializers.IntegerField()
    offset = serializers.IntegerField()
    rewards = serializers.DictField(required=False)

class DashboardSummarySerializer(SummarySerializer):
    learner_count = serializers.IntegerField()

class LearnerSummarySerializer(serializers.Serializer):
    learner = LearnerSerializer()
    summary = SummarySerializer()

class DashboardSerializer(serializers.Serializer):
    summary = DashboardSummarySerializer()
    learners = LearnerSummarySerializer(many=True)
    categories = CategorySerializer(many=True)
