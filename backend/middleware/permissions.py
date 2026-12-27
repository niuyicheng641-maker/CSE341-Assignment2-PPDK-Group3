"""Reusable DRF RBAC permission classes for the User Login Module.

Roles are taken from the verified JWT principal, never from request data.
These permission classes are the controller-facing guard; the service layer
repeats the essential checks so no endpoint can rely on the frontend.
"""
from rest_framework.permissions import BasePermission

from models.roles import Role
from services.loginService import authorization
from services.loginService.exceptions import LoginServiceError


class IsTeacher(BasePermission):
    """Allow only an authenticated caller with the teacher role."""

    message = "Teacher role is required for this action."

    def has_permission(self, request, view):
        principal = request.user
        return bool(
            principal
            and getattr(principal, "is_authenticated", False)
            and principal.role == Role.TEACHER.value
        )


class IsTeacherOrChild(BasePermission):
    """Allow an authenticated teacher or child principal."""

    message = "A teacher or learner session is required for this action."

    def has_permission(self, request, view):
        principal = request.user
        return bool(
            principal
            and getattr(principal, "is_authenticated", False)
            and principal.role in (Role.TEACHER.value, Role.CHILD.value)
        )


class HasActiveClassroomSession(BasePermission):
    """Require a currently active teacher-authorized classroom session."""

    message = "An active classroom session is required."

    def has_permission(self, request, view):
        principal = request.user
        if not principal or not getattr(principal, "is_authenticated", False):
            return False
        # Raises LoginServiceError (401/403) with a precise error code if not.
        authorization.require_active_classroom_session(principal)
        return True


__all__ = ["IsTeacher", "IsTeacherOrChild", "HasActiveClassroomSession"]
