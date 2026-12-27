"""Authorization roles used by the User Login Module.

Roles are authorization claims/constants, not a database entity: Assignment 1
defines user, learner and preference tables only (classroom_session is the
runtime session required by the security mechanism).
"""
from enum import Enum


class Role(str, Enum):
    """Roles carried in the JWT and checked by backend authorization."""

    TEACHER = "teacher"
    CHILD = "child"
