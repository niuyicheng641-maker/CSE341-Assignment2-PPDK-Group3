"""JWT creation and signature/claim decoding for the User Login Module.

JWTs are signed with HMAC-SHA256. The role is always taken from a signed token,
never from a request body or header. Teacher logout increments token_version;
child tokens additionally carry the classroom session id and are rejected once
that session is no longer active.
"""
import uuid
from datetime import datetime, timedelta, timezone

import jwt
from django.conf import settings

ACCESS_TOKEN_TYPE = "access"
REFRESH_TOKEN_TYPE = "refresh"


def _now():
    """Return the current UTC time."""
    return datetime.now(timezone.utc)


def _encode(payload, ttl_seconds, now=None):
    """Sign a JWT after adding standard registered claims."""
    issued_at = now or _now()
    expires_at = issued_at + timedelta(seconds=ttl_seconds)
    claims = {
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
        "iat": int(issued_at.timestamp()),
        "exp": int(expires_at.timestamp()),
        "jti": str(uuid.uuid4()),
        **payload,
    }
    return jwt.encode(
        claims,
        settings.JWT_SIGNING_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def create_access_token(
    *,
    teacher_id,
    role,
    token_version,
    learner_id=None,
    classroom_session_id=None,
    ttl_seconds=None,
    now=None,
):
    """Create an access token for a teacher or a learner inside a session."""
    role_value = getattr(role, "value", role)
    payload = {
        "type": ACCESS_TOKEN_TYPE,
        "role": role_value,
        "teacher_id": teacher_id,
        "learner_id": learner_id,
        "classroom_session_id": classroom_session_id,
        "token_version": token_version,
        "sub": str(learner_id if learner_id is not None else teacher_id),
    }
    ttl = settings.JWT_ACCESS_TTL_SECONDS if ttl_seconds is None else ttl_seconds
    return _encode(payload, ttl, now)


def create_refresh_token(*, teacher_id, token_version, ttl_seconds=None, now=None):
    """Create a refresh token for a teacher."""
    payload = {
        "type": REFRESH_TOKEN_TYPE,
        "role": "teacher",
        "teacher_id": teacher_id,
        "learner_id": None,
        "classroom_session_id": None,
        "token_version": token_version,
        "sub": str(teacher_id),
    }
    ttl = settings.JWT_REFRESH_TTL_SECONDS if ttl_seconds is None else ttl_seconds
    return _encode(payload, ttl, now)


def decode_token(token):
    """Verify signature, issuer, audience and expiry, then return claims.

    Raises:
        jwt.ExpiredSignatureError: token is expired.
        jwt.InvalidTokenError: token is malformed, forged, or has wrong claims.
    """
    return jwt.decode(
        token,
        settings.JWT_SIGNING_KEY,
        algorithms=[settings.JWT_ALGORITHM],
        audience=settings.JWT_AUDIENCE,
        issuer=settings.JWT_ISSUER,
        options={
            "require": [
                "exp",
                "iat",
                "iss",
                "aud",
                "sub",
                "jti",
                "type",
                "role",
                "token_version",
            ],
        },
    )
