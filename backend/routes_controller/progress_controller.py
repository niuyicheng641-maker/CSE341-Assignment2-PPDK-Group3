from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from services.progressService import progress_service
from .progress_serializers import CompletionSerializer, RecordSerializer, PageSerializer, ReportSerializer

class ProgressCompletionView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        serializer = CompletionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record, created = progress_service.record_completion(request.user, serializer.validated_data)
        return Response({"record": RecordSerializer(record).data, "created": created})

class OwnProgressView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        page = PageSerializer(data=request.query_params)
        page.is_valid(raise_exception=True)
        report = progress_service.own_progress(request.user, **page.validated_data)
        return Response(ReportSerializer(report).data)
