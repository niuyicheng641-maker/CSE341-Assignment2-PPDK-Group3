"""Authentication/session API controllers for the User Login Module."""
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from middleware.permissions import HasActiveClassroomSession, IsTeacher
from models.roles import Role
from services.loginService import auth_service
from services.loginService.exceptions import LoginServiceError

from .serializers import (
    ClassroomSessionSerializer,
    LearnerPreferenceSerializer,
    LearnerSerializer,
    LearnerSessionSerializer,
    TeacherLoginSerializer,
    TeacherSerializer,
    TokenRefreshSerializer,
)


class TeacherLoginView(APIView):
    """Teacher sign-in endpoint.

    POST /api/auth/teacher-login
    Body: {"username": "...", "password": "..."}
    Success 200: access/refresh JWTs, token type, lifetime, role and teacher
    profile. 400 for invalid input; 401 for wrong credentials; 403 for an
    inactive account. Tokens are signed by the backend; passwords are never
    returned.
    """

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        """Validate credentials, delegate to auth_service and return tokens."""
        serializer = TeacherLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = auth_service.teacher_login(**serializer.validated_data)
        return Response(
            {
                "access": result.access_token,
                "refresh": result.refresh_token,
                "token_type": "Bearer",
                "expires_in": result.access_expires_in,
                "role": Role.TEACHER.value,
                "teacher": TeacherSerializer(result.teacher).data,
            }
        )


class TokenRefreshView(APIView):
    """Exchange a valid teacher refresh token for a new token pair.

    POST /api/auth/token-refresh
    Body: {"refresh": "..."}
    Success 200: new access and refresh tokens. 400 for missing input; 401 for
    an expired/revoked/invalid refresh token.
    """

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        """Validate the refresh token through the service and return tokens."""
        serializer = TokenRefreshSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = auth_service.refresh_tokens(serializer.validated_data["refresh"])
        return Response(
            {
                "access": result.access_token,
                "refresh": result.refresh_token,
                "token_type": "Bearer",
                "expires_in": result.access_expires_in,
                "role": Role.TEACHER.value,
            }
        )


class LogoutView(APIView):
    """Teacher logout.

    POST /api/auth/logout (teacher JWT required)
    Success 200: every previously issued teacher/child token is invalidated and
    any active classroom session is closed. 401 for missing/invalid token.
    """

    permission_classes = [IsTeacher]

    def post(self, request):
        """Invalidate tokens and close the classroom session."""
        auth_service.logout(request.user)
        return Response({"detail": "Logged out successfully."})


class OpenClassroomSessionView(APIView):
    """Open a teacher-authorized classroom session for avatar selection.

    POST /api/auth/open-classroom-session (teacher JWT required)
    Success 200: new active classroom session. Any previous active session for
    the same teacher is closed first. 403 if the caller is not a teacher.
    """

    permission_classes = [IsTeacher]

    def post(self, request):
        """Open a new session via the service and return its state."""
        session = auth_service.open_classroom_session(request.user)
        return Response(
            {
                "detail": "Classroom session opened.",
                "classroom_session": ClassroomSessionSerializer(session).data,
            }
        )


class CloseClassroomSessionView(APIView):
    """Destroy/close the teacher's active classroom session.

    POST /api/auth/close-classroom-session (teacher JWT required)
    Success 200: closed session, or {"classroom_session": null} when none was
    active (idempotent). Child tokens tied to the closed session stop working.
    """

    permission_classes = [IsTeacher]

    def post(self, request):
        """Close the active session if present and return its state."""
        session = auth_service.close_classroom_session(request.user)
        if session is None:
            return Response(
                {
                    "detail": "No active classroom session.",
                    "classroom_session": None,
                }
            )
        return Response(
            {
                "detail": "Classroom session closed.",
                "classroom_session": ClassroomSessionSerializer(session).data,
            }
        )


class CurrentSessionView(APIView):
    """Return the server-verified authentication/session context.

    GET /api/auth/current-session (any valid access token)
    Success 200: role, teacher, active classroom session (or null), active
    learner and saved preferences (for a child token). A teacher token with no
    open session still returns 200 with classroom_session=null. 401 if the token
    is missing, expired, forged, revoked, or its classroom session is closed.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Serialize the current principal's session context."""
        context = auth_service.get_current_session(request.user)
        return Response(
            {
                "authenticated": True,
                "role": context.role,
                "teacher": TeacherSerializer(context.teacher).data,
                "classroom_session": (
                    ClassroomSessionSerializer(context.classroom_session).data
                    if context.classroom_session is not None
                    else None
                ),
                "active_learner": (
                    LearnerSerializer(context.learner).data
                    if context.learner is not None
                    else None
                ),
                "preferences": (
                    LearnerPreferenceSerializer(context.preference).data
                    if context.preference is not None
                    else None
                ),
            }
        )


class LearnerSessionView(APIView):
    """Select a learner avatar inside an active classroom session.

    POST /api/auth/learner-session (teacher JWT + active session required)
    Body: {"learner_id": <int>}
    Success 200: a child-scoped access token, classroom session, learner and
    saved preferences. 401 for an invalid teacher token; 403 when the caller is
    not a teacher, no classroom session is active, or the learner is not
    assigned to this teacher. The avatar is only an identifier; the backend
    checks the teacher session on every later child request.
    """

    permission_classes = [IsTeacher, HasActiveClassroomSession]

    def post(self, request):
        """Resolve the learner and issue a child token bound to the session."""
        serializer = LearnerSessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = auth_service.start_learner_session(
            request.user, serializer.validated_data["learner_id"]
        )
        return Response(
            {
                "access": result.access_token,
                "token_type": "Bearer",
                "expires_in": result.access_expires_in,
                "role": Role.CHILD.value,
                "classroom_session": ClassroomSessionSerializer(
                    result.classroom_session
                ).data,
                "learner": LearnerSerializer(result.learner).data,
                "preferences": LearnerPreferenceSerializer(
                    result.preference
                ).data,
            }
        )
