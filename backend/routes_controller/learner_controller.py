"""Learner profile and preference API controllers for the User Login Module."""
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from middleware.permissions import (
    HasActiveClassroomSession,
    IsTeacher,
    IsTeacherOrChild,
)
from services.loginService import learner_service

from .serializers import (
    ClassroomSessionSerializer,
    LearnerCreateSerializer,
    LearnerPreferenceSerializer,
    LearnerPreferenceUpdateSerializer,
    LearnerSerializer,
    LearnerUpdateSerializer,
)


class LearnerListView(APIView):
    """List learners for avatar selection or create a learner profile.

    GET /api/learner (teacher JWT + active classroom session)
        Success 200: {"classroom_session": ..., "learners": [...]} for avatar
        selection. 403 if there is no open classroom session (or caller is not
        a teacher).
    POST /api/learner (teacher JWT; no active session required)
        Body: {"display_name": "...", "avatar_key": "..."}
        Success 200: newly created learner with default preferences. 400 for
        invalid/duplicate avatar input.
    """

    def get_permissions(self):
        """POST is profile management; GET additionally needs a live session."""
        if self.request.method == "POST":
            return [IsTeacher()]
        return [IsTeacher(), HasActiveClassroomSession()]

    def get(self, request):
        """Return the active session and the teacher's learners."""
        session, learners = learner_service.list_learners(request.user)
        return Response(
            {
                "classroom_session": ClassroomSessionSerializer(session).data,
                "learners": LearnerSerializer(learners, many=True).data,
            }
        )

    def post(self, request):
        """Validate input, create the learner and return the profile."""
        serializer = LearnerCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        learner = learner_service.create_learner(
            request.user, **serializer.validated_data
        )
        return Response(LearnerSerializer(learner).data)


class LearnerDetailView(APIView):
    """Update one of the teacher's learners.

    PATCH /api/learner/{learner_id} (teacher JWT required)
    Body: any subset of {"display_name", "avatar_key"}.
    Success 200: updated learner profile. 400 for invalid/duplicate input; 403
    for a learner not assigned to the authenticated teacher.
    """

    permission_classes = [IsTeacher]

    def patch(self, request, learner_id):
        """Apply validated profile changes through the service."""
        serializer = LearnerUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        learner = learner_service.update_learner(
            request.user, learner_id, serializer.validated_data
        )
        return Response(LearnerSerializer(learner).data)


class LearnerPreferenceView(APIView):
    """Read or update a learner's saved preferences.

    GET /api/learner/{learner_id}/preferences
        Teacher: allowed for learners assigned to that teacher.
        Child: allowed only for the child's own learner while the classroom
        session that issued the child token is active.
        Success 200: {"learner": ..., "preferences": ...}. 403 for any other
        learner or for an unknown learner (no resource-id probing).
    PUT/PATCH /api/learner/{learner_id}/preferences (teacher only)
        Body: any subset of font_size (12-32), high_contrast, speech_enabled,
        speech_rate (1-10). Omitted fields stay unchanged.
        Success 200: updated learner and preferences. 400 for invalid values;
        403 for child callers or unassigned learners.
    """

    permission_classes = [IsTeacherOrChild]

    def get(self, request, learner_id):
        """Return a learner and its saved preferences."""
        learner, preference = learner_service.get_preferences(
            request.user, learner_id
        )
        return Response(
            {
                "learner": LearnerSerializer(learner).data,
                "preferences": LearnerPreferenceSerializer(preference).data,
            }
        )

    def put(self, request, learner_id):
        """Update preferences with a PUT (partial update accepted)."""
        return self._update(request, learner_id)

    def patch(self, request, learner_id):
        """Update preferences with a PATCH."""
        return self._update(request, learner_id)

    def _update(self, request, learner_id):
        """Validate and delegate a preference update to the service."""
        serializer = LearnerPreferenceUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        learner, preference = learner_service.update_preferences(
            request.user, learner_id, serializer.validated_data
        )
        return Response(
            {
                "detail": "Learner preferences updated.",
                "learner": LearnerSerializer(learner).data,
                "preferences": LearnerPreferenceSerializer(preference).data,
            }
        )
