from django.urls import path
from rest_framework import serializers
from rest_framework.views import APIView
from rest_framework.response import Response
from middleware.permissions import IsTeacherOrChild, HasActiveClassroomSession
from services.activityService import activities


class Completion(serializers.Serializer):
    duration_seconds = serializers.IntegerField(min_value=0, max_value=86400, default=0)
    attempt_id = serializers.UUIDField()
    activity_id = serializers.SlugField(max_length=50)
    learner_id = serializers.IntegerField(min_value=1)
    answers = serializers.ListField(max_length=100, child=serializers.ListField(
        child=serializers.JSONField(), max_length=50, allow_empty=False))


class Catalog(APIView):
    permission_classes = [IsTeacherOrChild, HasActiveClassroomSession]

    def get(self, request):
        return Response(activities.catalog(request.user))


class Complete(APIView):
    permission_classes = Catalog.permission_classes

    def post(self, request):
        data = Completion(data=request.data)
        data.is_valid(raise_exception=True)
        return Response(activities.complete(request.user, **data.validated_data))


class History(APIView):
    permission_classes = Catalog.permission_classes

    def get(self, request):
        offset = serializers.IntegerField(min_value=0, max_value=2147483647).run_validation(
            request.query_params.get("offset", 0))
        return Response(activities.history(request.user, offset))


urlpatterns = [
    path("activities", Catalog.as_view()),
    path("activities/history", History.as_view()),
    path("activities/complete", Complete.as_view()),
]
