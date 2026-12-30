"""Reusable role/session/learner authorization rules.

All authorization decisions are server-side and are reached only through the
service layer. Controllers may also use the DRF permission classes in
middleware/permissions.py, which delegate to these helpers.
"""
from models.roles import Role
from repository import classroom_session_repository, learner_repository

from .exceptions import LoginServiceError


def _forbidden(message="You do not have permission to perform this action.", code="forbidden"):
    return LoginServiceError(message, code=code, status_code=403)


def require_role(principal, *allowed_roles):
    """Raise 403 unless the authenticated principal has one of the roles."""
    allowed = {getattr(role, "value", role) for role in allowed_roles}
    if (
        not getattr(principal, "is_authenticated", False)
        or getattr(principal, "role", None) not in allowed
    ):
        raise _forbidden("You do not have permission to perform this action.")


def require_teacher(principal):
    """Allow only the teacher role."""
    require_role(principal, Role.TEACHER)


def require_teacher_or_child(principal):
    """Allow only teacher or child roles."""
    require_role(principal, Role.TEACHER, Role.CHILD)


def require_active_classroom_session(principal):
    """Return the active session or raise if avatar entry is not authorized.

    A teacher without an active session receives 403. A child whose signed
    session is closed/replaced receives 401 because the token itself is no
    longer valid.
    """
    role = getattr(principal, "role", None)
    session = classroom_session_repository.get_active_for_teacher(principal.teacher_id)
    if session is None:
        if role == Role.CHILD.value:
            raise LoginServiceError(
                "The classroom session is no longer active.",
                code="classroom_session_inactive",
                status_code=401,
            )
        raise LoginServiceError(
            "An active classroom session is required before selecting a learner.",
            code="classroom_session_required",
            status_code=403,
        )
    if role == Role.CHILD.value and str(session.id) != str(
        getattr(principal, "classroom_session_id", None)
    ):
        raise LoginServiceError(
            "The classroom session is no longer active.",
            code="classroom_session_inactive",
            status_code=401,
        )
    return session


def require_learner_access(principal, learner_id):
    """Return a learner only when the caller is allowed to access it.

    Teachers may access learners assigned to them. Children may access only
    their own learner while their classroom session is active. Every other
    case returns 403 (even if the learner does not exist, to avoid leaking
    which learner ids exist).
    """
    role = getattr(principal, "role", None)
    if role == Role.CHILD.value:
        # Defense in depth: authentication also checks the session, but a
        # child must never reach a learner outside a live session.
        require_active_classroom_session(principal)

    learner = learner_repository.get_learner_by_id(learner_id)
    if learner is None:
        raise _forbidden("You do not have access to this learner.")

    if role == Role.TEACHER.value:
        if learner.teacher_id != principal.teacher_id:
            raise _forbidden("You do not have access to this learner.")
    elif role == Role.CHILD.value:
        if (
            learner.id != getattr(principal, "learner_id", None)
            or learner.teacher_id != principal.teacher_id
        ):
            raise _forbidden("You do not have access to this learner.")
    else:
        raise _forbidden()
    return learner
