"""Service-level errors translated to HTTP responses by the controller layer."""


class LoginServiceError(Exception):
    """A business/auth error with an explicit code and HTTP status.

    Attributes:
        message: Human-readable explanation safe to return to the client.
        code: Machine-readable error code for frontend/team consumption.
        status_code: HTTP status requested by the service (400/401/403).
        details: Optional structured details (e.g. per-field validation errors).
    """

    def __init__(self, message, *, code="invalid_request", status_code=400, details=None):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details
