"""The authenticated caller reconstructed from a verified JWT."""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class AuthenticatedPrincipal:
    """A teacher or child identity accepted by DRF authentication.

    DRF expects ``request.user`` to be user-like; the properties below satisfy
    its authentication/permission checks without exposing the Django user model
    to the frontend or trusting any client-supplied role.
    """

    user_id: int
    role: str
    teacher_id: int
    token_version: int
    learner_id: Optional[int] = None
    classroom_session_id: Optional[str] = None

    @property
    def is_authenticated(self):
        """Always True for a successfully verified token."""
        return True

    @property
    def is_anonymous(self):
        """Always False for a successfully verified token."""
        return False

    @property
    def pk(self):
        """Identifier of the concrete teacher or learner represented."""
        return self.user_id

    def __str__(self):
        return f"{self.role}:{self.user_id}"
