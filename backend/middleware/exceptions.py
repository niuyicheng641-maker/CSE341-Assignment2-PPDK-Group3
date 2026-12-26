"""Consistent JSON error responses for every API failure.

The frontend expects ``{"error": {"code": ..., "message": ..., "details": ...}}``
for 400, 401, 403 and other handled API errors. 401 responses also carry the
``WWW-Authenticate: Bearer`` header.
"""
from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from services.loginService.exceptions import LoginServiceError


def _error_payload(code, message, details=None):
    error = {"code": code, "message": message}
    if details is not None:
        error["details"] = details
    return {"error": error}


def login_exception_handler(exc, context):
    """Translate LoginServiceError and DRF exceptions into the API error shape."""
    if isinstance(exc, LoginServiceError):
        response = Response(
            _error_payload(exc.code, exc.message, exc.details),
            status=exc.status_code,
        )
        if exc.status_code == 401:
            response["WWW-Authenticate"] = "Bearer"
        return response

    response = drf_exception_handler(exc, context)
    if response is None:
        return None

    data = response.data
    status_code = response.status_code
    details = None
    message = None

    if isinstance(data, dict) and "detail" in data:
        message = str(data["detail"])
    elif isinstance(data, (dict, list)):
        details = data

    if isinstance(exc, (exceptions.NotAuthenticated, exceptions.AuthenticationFailed)):
        code = "unauthorized"
        message = message or "Authentication credentials were not provided or are invalid."
    elif isinstance(exc, exceptions.PermissionDenied):
        code = "forbidden"
        message = message or "You do not have permission to perform this action."
    elif isinstance(exc, exceptions.ValidationError):
        code = "invalid_input"
        message = "Invalid input."
        details = data
    elif isinstance(exc, exceptions.NotFound):
        code = "not_found"
        message = message or "The requested resource was not found."
    elif isinstance(exc, exceptions.MethodNotAllowed):
        code = "method_not_allowed"
        message = message or "This HTTP method is not allowed for this endpoint."
    else:
        code = getattr(exc, "default_code", "error")
        if status_code == 400:
            code = "invalid_input"
            message = message or "Invalid input."
        elif status_code == 403:
            code = "forbidden"
            message = message or "You do not have permission to perform this action."
        elif status_code == 401:
            code = "unauthorized"
            message = message or "Authentication is required."
        else:
            message = message or "Request failed."

    response.data = _error_payload(code, message, details)
    if status_code == 401 and "WWW-Authenticate" not in response:
        response["WWW-Authenticate"] = "Bearer"
    return response
