"""Input validation and output serialization for the User Login Module API."""
from rest_framework import serializers


# ---------------------------------------------------------------------------
# Output serializers (plain serializers: the controller never imports models)
# ---------------------------------------------------------------------------
class TeacherSerializer(serializers.Serializer):
    """Public teacher profile returned in auth/session responses."""

    id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(read_only=True)
    first_name = serializers.CharField(read_only=True)
    last_name = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)


class LearnerSerializer(serializers.Serializer):
    """Learner profile used for avatar selection and session responses."""

    id = serializers.IntegerField(read_only=True)
    display_name = serializers.CharField(read_only=True)
    avatar_key = serializers.CharField(read_only=True)


class LearnerPreferenceSerializer(serializers.Serializer):
    """Saved per-learner accessibility/interaction preferences."""

    font_size = serializers.IntegerField(read_only=True)
    high_contrast = serializers.BooleanField(read_only=True)
    speech_enabled = serializers.BooleanField(read_only=True)
    speech_rate = serializers.IntegerField(read_only=True)


class ClassroomSessionSerializer(serializers.Serializer):
    """Teacher-authorized classroom session state."""

    id = serializers.UUIDField(read_only=True)
    opened_at = serializers.DateTimeField(read_only=True)
    closed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    is_active = serializers.BooleanField(read_only=True)


# ---------------------------------------------------------------------------
# Input serializers
# ---------------------------------------------------------------------------
class TeacherLoginSerializer(serializers.Serializer):
    """Body for POST /api/auth/teacher-login."""

    username = serializers.CharField(max_length=150)
    password = serializers.CharField(
        max_length=128, trim_whitespace=False, write_only=True
    )


class TokenRefreshSerializer(serializers.Serializer):
    """Body for POST /api/auth/token-refresh."""

    refresh = serializers.CharField(write_only=True)


class LearnerSessionSerializer(serializers.Serializer):
    """Body for POST /api/auth/learner-session (avatar selection)."""

    learner_id = serializers.IntegerField(min_value=1)


class LearnerCreateSerializer(serializers.Serializer):
    """Body for POST /api/learner."""

    display_name = serializers.CharField(max_length=120)
    avatar_key = serializers.CharField(max_length=64)


class LearnerUpdateSerializer(serializers.Serializer):
    """Body for PATCH /api/learner/{learner_id}."""

    display_name = serializers.CharField(max_length=120, required=False)
    avatar_key = serializers.CharField(max_length=64, required=False)

    def validate(self, attrs):
        """Reject an update that contains neither editable field."""
        if not attrs:
            raise serializers.ValidationError(
                "At least one of display_name or avatar_key is required."
            )
        return attrs


class LearnerPreferenceUpdateSerializer(serializers.Serializer):
    """Body for PUT/PATCH /api/learner/{learner_id}/preferences.

    Any subset of fields may be supplied; omitted fields remain unchanged.
    """

    font_size = serializers.IntegerField(min_value=12, max_value=32, required=False)
    high_contrast = serializers.BooleanField(required=False)
    speech_enabled = serializers.BooleanField(required=False)
    speech_rate = serializers.IntegerField(min_value=1, max_value=10, required=False)

    def validate(self, attrs):
        """Reject an empty preference update."""
        if not attrs:
            raise serializers.ValidationError(
                "At least one preference field is required."
            )
        return attrs
