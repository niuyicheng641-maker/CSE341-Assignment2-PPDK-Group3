"""Teacher authentication, JWT lifecycle, classroom session and principal logic.

This service owns all auth decisions. It never queries the ORM directly: all
data access is delegated to the repository layer.
"""
from dataclasses import dataclass
from typing import Any, Optional

import jwt
from django.conf import settings
from django.db import transaction

from models.roles import Role
from repository import (
    classroom_session_repository,
    learner_repository,
    preference_repository,
    teacher_repository,
)

from . import authorization, tokens
from .exceptions import LoginServiceError
from .principal import AuthenticatedPrincipal


@dataclass(frozen=True)
class TeacherAuthResult:
    """Result of a successful teacher login."""

    teacher: Any
    access_token: str
    refresh_token: str
    access_expires_in: int


@dataclass(frozen=True)
class TokenRefreshResult:
    """Result of rotating a teacher's access/refresh tokens."""

    teacher: Any
    access_token: str
    refresh_token: str
    access_expires_in: int


@dataclass(frozen=True)
class LearnerSessionResult:
    """Result of selecting an avatar: a child-scoped access token."""

    learner: Any
    preference: Any
    classroom_session: Any
    access_token: str
    access_expires_in: int


@dataclass(frozen=True)
class SessionContext:
    """Current server-verified session for a teacher or child."""

    role: str
    teacher: Any
    classroom_session: Any = None
    learner: Any = None
    preference: Any = None


def _invalid_token(message="The access token is invalid.", code="invalid_token", status_code=401):
    return LoginServiceError(message, code=code, status_code=status_code)


def _get_or_create_preference(learner_id):
    """Return a learner's preference, creating defaults if absent."""
    preference = preference_repository.get_preference(learner_id)
    if preference is None:
        preference = preference_repository.create_preference(learner_id)
    return preference


def teacher_login(username, password):
    """Authenticate a teacher and issue an access token plus a refresh token.

    Raises:
        LoginServiceError: 400 for missing input, 401 for bad credentials,
            403 for an inactive account.
    """
    username = (username or "").strip()
    if not username or not password:
        raise LoginServiceError(
            "Username and password are required.",
            code="invalid_input",
            status_code=400,
        )

    teacher = teacher_repository.get_teacher_by_username(username)
    if teacher is None or not teacher.check_password(password):
        raise LoginServiceError(
            "Invalid username or password.",
            code="invalid_credentials",
            status_code=401,
        )
    if not teacher.is_active:
        raise LoginServiceError(
            "This teacher account is inactive.",
            code="account_inactive",
            status_code=403,
        )

    access_token = tokens.create_access_token(
        teacher_id=teacher.id,
        role=Role.TEACHER,
        token_version=teacher.token_version,
    )
    refresh_token = tokens.create_refresh_token(
        teacher_id=teacher.id,
        token_version=teacher.token_version,
    )
    return TeacherAuthResult(
        teacher=teacher,
        access_token=access_token,
        refresh_token=refresh_token,
        access_expires_in=settings.JWT_ACCESS_TTL_SECONDS,
    )


def refresh_tokens(refresh_token):
    """Verify a refresh token and return fresh access and refresh tokens."""
    try:
        claims = tokens.decode_token(refresh_token)
    except jwt.ExpiredSignatureError as exc:
        raise _invalid_token("The refresh token has expired.", "token_expired") from exc
    except jwt.InvalidTokenError as exc:
        raise _invalid_token("The refresh token is invalid.", "invalid_token") from exc

    if (
        claims.get("type") != tokens.REFRESH_TOKEN_TYPE
        or claims.get("role") != Role.TEACHER.value
    ):
        raise _invalid_token("The refresh token is invalid.")

    teacher_id = claims.get("teacher_id")
    token_version = claims.get("token_version")
    if (
        not isinstance(teacher_id, int)
        or isinstance(teacher_id, bool)
        or not isinstance(token_version, int)
        or isinstance(token_version, bool)
        or claims.get("sub") != str(teacher_id)
    ):
        raise _invalid_token("The refresh token is invalid.")

    teacher = teacher_repository.get_teacher_by_id(teacher_id)
    if teacher is None or not teacher.is_active:
        raise _invalid_token("The teacher account is not active.")
    if teacher.token_version != token_version:
        raise _invalid_token(
            "The token has been revoked. Please sign in again.",
            "token_revoked",
        )

    access_token = tokens.create_access_token(
        teacher_id=teacher.id,
        role=Role.TEACHER,
        token_version=teacher.token_version,
    )
    new_refresh_token = tokens.create_refresh_token(
        teacher_id=teacher.id,
        token_version=teacher.token_version,
    )
    return TokenRefreshResult(
        teacher=teacher,
        access_token=access_token,
        refresh_token=new_refresh_token,
        access_expires_in=settings.JWT_ACCESS_TTL_SECONDS,
    )


def logout(principal):
    """Log out a teacher: revoke every issued token and end any session."""
    authorization.require_teacher(principal)
    teacher = teacher_repository.get_teacher_by_id(principal.teacher_id)
    if teacher is None:
        raise _invalid_token("The teacher account is not active.")

    with transaction.atomic():
        teacher_repository.increment_token_version(principal.teacher_id)
        classroom_session_repository.close_active_for_teacher(principal.teacher_id)
    return None


def open_classroom_session(principal):
    """Open a new authorized classroom session for the teacher.

    Any previous active session is closed first, so old child tokens stop
    working and only one active session exists per teacher.
    """
    authorization.require_teacher(principal)
    with transaction.atomic():
        classroom_session_repository.close_active_for_teacher(principal.teacher_id)
        return classroom_session_repository.create_session(principal.teacher_id)


def close_classroom_session(principal):
    """Close the teacher's active classroom session; return it or None."""
    authorization.require_teacher(principal)
    session = classroom_session_repository.get_active_for_teacher(principal.teacher_id)
    if session is None:
        return None
    return classroom_session_repository.close_session(session)


def get_current_session(principal):
    """Return the server-verified auth context for current-session endpoints."""
    role = getattr(principal, "role", None)
    if role not in (Role.TEACHER.value, Role.CHILD.value):
        raise LoginServiceError(
            "You do not have permission to perform this action.",
            code="forbidden",
            status_code=403,
        )
    teacher = teacher_repository.get_teacher_by_id(principal.teacher_id)
    if teacher is None or not teacher.is_active:
        raise _invalid_token("The teacher account is not active.")

    if role == Role.TEACHER.value:
        session = classroom_session_repository.get_active_for_teacher(teacher.id)
        return SessionContext(
            role=role,
            teacher=teacher,
            classroom_session=session,
        )

    session = authorization.require_active_classroom_session(principal)
    learner = authorization.require_learner_access(principal, principal.learner_id)
    preference = _get_or_create_preference(learner.id)
    return SessionContext(
        role=role,
        teacher=teacher,
        classroom_session=session,
        learner=learner,
        preference=preference,
    )


def start_learner_session(principal, learner_id):
    """Select a learner inside an active teacher session.

    The avatar selection is accepted only for a teacher with an active
    classroom session and only for a learner assigned to that teacher. It
    returns a child-scoped access token carrying the session id; it does not
    issue a refresh token.
    """
    authorization.require_teacher(principal)
    session = authorization.require_active_classroom_session(principal)
    learner = authorization.require_learner_access(principal, learner_id)
    preference = _get_or_create_preference(learner.id)
    access_token = tokens.create_access_token(
        teacher_id=principal.teacher_id,
        role=Role.CHILD,
        token_version=principal.token_version,
        learner_id=learner.id,
        classroom_session_id=str(session.id),
    )
    return LearnerSessionResult(
        learner=learner,
        preference=preference,
        classroom_session=session,
        access_token=access_token,
        access_expires_in=settings.JWT_ACCESS_TTL_SECONDS,
    )


def authenticate_access_token(raw_token):
    """Verify an access token and rebuild the principal from trusted claims.

    The role, teacher, learner and session are always read from the signed
    token and re-checked against the database; request data is never trusted
    for authentication.
    """
    try:
        claims = tokens.decode_token(raw_token)
    except jwt.ExpiredSignatureError as exc:
        raise _invalid_token("The access token has expired.", "token_expired") from exc
    except jwt.InvalidTokenError as exc:
        raise _invalid_token("The access token is invalid.", "invalid_token") from exc

    if claims.get("type") != tokens.ACCESS_TOKEN_TYPE:
        raise _invalid_token("The access token is invalid.")

    role = claims.get("role")
    if role not in (Role.TEACHER.value, Role.CHILD.value):
        raise _invalid_token("The access token is invalid.")

    teacher_id = claims.get("teacher_id")
    token_version = claims.get("token_version")
    if (
        not isinstance(teacher_id, int)
        or isinstance(teacher_id, bool)
        or not isinstance(token_version, int)
        or isinstance(token_version, bool)
    ):
        raise _invalid_token("The access token is invalid.")

    sub = claims.get("sub")
    teacher = teacher_repository.get_teacher_by_id(teacher_id)
    if teacher is None or not teacher.is_active:
        raise _invalid_token("The teacher account is not active.")
    if teacher.token_version != token_version:
        raise _invalid_token(
            "The token has been revoked. Please sign in again.",
            "token_revoked",
        )

    if role == Role.TEACHER.value:
        if sub != str(teacher_id):
            raise _invalid_token("The access token is invalid.")
        return AuthenticatedPrincipal(
            user_id=teacher_id,
            role=role,
            teacher_id=teacher_id,
            token_version=token_version,
        )

    # Child tokens are valid only for the learner they name and only while the
    # exact teacher-authorized classroom session that issued them is active.
    learner_id = claims.get("learner_id")
    session_id = claims.get("classroom_session_id")
    if (
        not isinstance(learner_id, int)
        or isinstance(learner_id, bool)
        or not isinstance(session_id, str)
        or not session_id
        or sub != str(learner_id)
    ):
        raise _invalid_token("The access token is invalid.")

    learner = learner_repository.get_learner_by_id(learner_id)
    if learner is None or learner.teacher_id != teacher_id:
        raise _invalid_token("The access token is invalid.")

    session = classroom_session_repository.get_active_for_teacher(teacher_id)
    if session is None or str(session.id) != session_id:
        raise LoginServiceError(
            "The classroom session is no longer active.",
            code="classroom_session_inactive",
            status_code=401,
        )
    return AuthenticatedPrincipal(
        user_id=learner_id,
        role=role,
        teacher_id=teacher_id,
        token_version=token_version,
        learner_id=learner_id,
        classroom_session_id=session_id,
    )
