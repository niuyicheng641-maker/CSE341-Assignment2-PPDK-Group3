"""Function-view RBAC decorator, reusable by other backend modules.

Prefer the DRF permission classes for APIView classes. This decorator is for
function-based Django/DRF views that need the same teacher/child role check.
"""
from functools import wraps

from services.loginService import authorization
from services.loginService.exceptions import LoginServiceError


def roles_required(*allowed_roles):
    """Require authentication and one of ``allowed_roles`` for a view function.

    Example::

        @roles_required("teacher")
        def dashboard_view(request):
            ...

    The caller's role comes from the verified JWT attached to ``request.user``.
    Unauthenticated callers get 401; authenticated callers with another role
    get 403, both rendered as JSON by the custom DRF exception handler when the
    decorated view is a DRF view.
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            principal = getattr(request, "user", None)
            if not principal or not getattr(principal, "is_authenticated", False):
                raise LoginServiceError(
                    "Authentication credentials were not provided or are invalid.",
                    code="unauthorized",
                    status_code=401,
                )
            authorization.require_role(principal, *allowed_roles)
            return view_func(request, *args, **kwargs)

        return wrapped

    return decorator
