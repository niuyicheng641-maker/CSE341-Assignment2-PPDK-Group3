from rest_framework.views import APIView
from rest_framework.response import Response
from middleware.permissions import IsTeacher
from services.dashboardService import dashboard_service
from .progress_serializers import PageSerializer, ReportSerializer, DashboardSerializer

class DashboardView(APIView):
    permission_classes = [IsTeacher]
    def get(self, request):
        return Response(DashboardSerializer(dashboard_service.dashboard(request.user)).data)

class LearnerReportView(APIView):
    permission_classes = [IsTeacher]
    def get(self, request, learner_id):
        page = PageSerializer(data=request.query_params)
        page.is_valid(raise_exception=True)
        report = dashboard_service.learner_report(request.user, learner_id, **page.validated_data)
        return Response(ReportSerializer(report).data)
