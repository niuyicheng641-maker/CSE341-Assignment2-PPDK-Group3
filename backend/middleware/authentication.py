"""DRF authentication class that verifies ``Authorization: Bearer <JWT>``."""
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from services.loginService import auth_service
from services.loginService.exceptions import LoginServiceError


class JWTBearerAuthentication(BaseAuthentication):
    """Authenticate API requests using an access token from the User Login Module.

    The token is verified by ``auth_service.authenticate_access_token``; the
    resulting principal (role, teacher, learner, session) is attached to
    ``request.user``. Requests without a header remain anonymous and protected
    views are expected to reject them with 401.
    """

    keyword = "Bearer"

    def authenticate(self, request):
        """Return (principal, token) for a valid bearer token, None if absent."""
        header = request.META.get("HTTP_AUTHORIZATION")
        if not header:
            return None

        parts = header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1]:
            raise AuthenticationFailed(
                "Authorization header must be: Bearer <token>."
            )

        try:
            principal = auth_service.authenticate_access_token(parts[1])
        except LoginServiceError as exc:
            raise AuthenticationFailed(exc.message, code=exc.code) from exc
        return principal, parts[1]

    def authenticate_header(self, request):
        """Signal to DRF that unauthenticated requests should return 401."""
        return self.keyword
