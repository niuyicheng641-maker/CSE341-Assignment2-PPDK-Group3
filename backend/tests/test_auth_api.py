"""API/security tests for the User Login Module.

Covers the Assignment 1 Table 7.2 evidence cases (no login -> 401, avatar
selection without a classroom session -> 403, cross-learner access -> 403,
valid teacher flow -> 200, expired JWT -> 401) plus JWT logout, classroom
session lifecycle, role restrictions and input validation.
"""
from datetime import datetime, timedelta, timezone

import jwt
from django.conf import settings
from rest_framework.test import APITestCase

from models.classroom_session import ClassroomSession
from models.learner import Learner
from models.learner_preference import LearnerPreference
from models.teacher import Teacher
from services.loginService import tokens

TEACHER_LOGIN = "/api/auth/teacher-login"
TOKEN_REFRESH = "/api/auth/token-refresh"
LOGOUT = "/api/auth/logout"
OPEN_SESSION = "/api/auth/open-classroom-session"
CLOSE_SESSION = "/api/auth/close-classroom-session"
CURRENT_SESSION = "/api/auth/current-session"
LEARNER_SESSION = "/api/auth/learner-session"
LEARNER_LIST = "/api/learner"
LEARNER_PREFS = "/api/learner/{learner_id}/preferences"

TEACHER1 = {"username": "teacher1", "password": "Teach@12345"}


class UserLoginApiTests(APITestCase):
    """End-to-end API tests using the demo fixture plus extra test records."""

    fixtures = ["demo_data"]

    @staticmethod
    def _auth(token):
        """Build an Authorization header for the given bearer token."""
        return {"HTTP_AUTHORIZATION": f"Bearer {token}"}

    def _login(self, username="teacher1", password="Teach@12345"):
        """Log a teacher in and return the token payload."""
        response = self.client.post(
            TEACHER_LOGIN,
            {"username": username, "password": password},
            format="json",
        )
        self.assertEqual(response.status_code, 200, response.content)
        return response.data

    def _open_session(self, access):
        """Open a classroom session as the teacher and return it."""
        response = self.client.post(OPEN_SESSION, **self._auth(access))
        self.assertEqual(response.status_code, 200, response.content)
        return response.data["classroom_session"]

    def _select_learner(self, access, learner_id=1):
        """Select a learner avatar inside the active session."""
        response = self.client.post(
            LEARNER_SESSION,
            {"learner_id": learner_id},
            format="json",
            **self._auth(access),
        )
        self.assertEqual(response.status_code, 200, response.content)
        return response.data

    # ------------------------------------------------------------------
    # Assignment 1 Table 7.2 evidence cases
    # ------------------------------------------------------------------
    def test_case_1_protected_api_without_login_returns_401(self):
        """Test case 1: no token at all must not reach a protected endpoint."""
        for url in (CURRENT_SESSION, LEARNER_LIST):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 401)
                self.assertEqual(response.data["error"]["code"], "unauthorized")
                self.assertEqual(response["WWW-Authenticate"], "Bearer")

    def test_case_2_avatar_selection_without_classroom_session_rejected(self):
        """Test case 2: a teacher login without opening a session is not enough."""
        access = self._login()["access"]
        response = self.client.post(
            LEARNER_SESSION,
            {"learner_id": 1},
            format="json",
            **self._auth(access),
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.data["error"]["code"], "classroom_session_required"
        )

        # The avatar-selection listing is also gated by an active session.
        listing = self.client.get(LEARNER_LIST, **self._auth(access))
        self.assertEqual(listing.status_code, 403)
        self.assertEqual(listing.data["error"]["code"], "classroom_session_required")

    def test_case_3_child_cannot_access_another_learners_preferences(self):
        """Test case 3: a child token may read only its own preferences."""
        access = self._login()["access"]
        self._open_session(access)
        child_access = self._select_learner(access, learner_id=1)["access"]

        for forbidden_learner_id in (2, 999):
            with self.subTest(learner_id=forbidden_learner_id):
                response = self.client.get(
                    LEARNER_PREFS.format(learner_id=forbidden_learner_id),
                    **self._auth(child_access),
                )
                self.assertEqual(response.status_code, 403)
                self.assertEqual(response.data["error"]["code"], "forbidden")

        own = self.client.get(
            LEARNER_PREFS.format(learner_id=1), **self._auth(child_access)
        )
        self.assertEqual(own.status_code, 200)
        self.assertEqual(own.data["learner"]["id"], 1)
        self.assertEqual(own.data["preferences"]["font_size"], 20)

    def test_case_4_teacher_login_open_list_update_flow(self):
        """Test case 4: valid teacher can complete the full avatar workflow."""
        login = self._login()
        access = login["access"]
        self.assertEqual(login["role"], "teacher")
        self.assertEqual(login["token_type"], "Bearer")
        self.assertEqual(len(access.split(".")), 3)
        self.assertIn("refresh", login)
        self.assertEqual(
            set(login["teacher"].keys()),
            {"id", "username", "first_name", "last_name", "email"},
        )

        session = self._open_session(access)
        self.assertTrue(session["is_active"])

        listing = self.client.get(LEARNER_LIST, **self._auth(access))
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(
            {learner["id"] for learner in listing.data["learners"]}, {1, 2, 3}
        )
        self.assertEqual(listing.data["classroom_session"]["id"], session["id"])

        update = self.client.put(
            LEARNER_PREFS.format(learner_id=1),
            {"font_size": 22, "high_contrast": False},
            format="json",
            **self._auth(access),
        )
        self.assertEqual(update.status_code, 200)
        self.assertEqual(update.data["preferences"]["font_size"], 22)
        self.assertFalse(update.data["preferences"]["high_contrast"])
        # Omitted fields stay unchanged.
        self.assertEqual(update.data["preferences"]["speech_rate"], 4)

        saved = LearnerPreference.objects.get(learner_id=1)
        self.assertEqual(saved.font_size, 22)
        self.assertFalse(saved.high_contrast)
        self.assertEqual(saved.speech_rate, 4)

        current = self.client.get(CURRENT_SESSION, **self._auth(access))
        self.assertEqual(current.status_code, 200)
        self.assertEqual(current.data["role"], "teacher")
        self.assertEqual(current.data["classroom_session"]["id"], session["id"])

    def test_case_5_expired_jwt_returns_401(self):
        """Test case 5: a correctly signed but expired JWT must be rejected."""
        expired = tokens.create_access_token(
            teacher_id=1,
            role="teacher",
            token_version=0,
            ttl_seconds=60,
            now=datetime.now(timezone.utc) - timedelta(hours=1),
        )
        response = self.client.get(CURRENT_SESSION, **self._auth(expired))
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.data["error"]["code"], "unauthorized")

    # ------------------------------------------------------------------
    # Password storage and login validation
    # ------------------------------------------------------------------
    def test_seed_teacher_password_is_hashed_not_plaintext(self):
        """The fixture stores a PBKDF2 hash, never the demo password."""
        teacher = Teacher.objects.get(username="teacher1")
        self.assertNotEqual(teacher.password, "Teach@12345")
        self.assertTrue(teacher.password.startswith("pbkdf2_sha256$"))
        self.assertTrue(teacher.check_password("Teach@12345"))

    def test_bad_credentials_and_missing_fields(self):
        """Wrong or missing credentials yield 401 / 400, never a login."""
        wrong = self.client.post(
            TEACHER_LOGIN,
            {"username": "teacher1", "password": "wrong-password"},
            format="json",
        )
        self.assertEqual(wrong.status_code, 401)
        self.assertEqual(wrong.data["error"]["code"], "invalid_credentials")

        unknown = self.client.post(
            TEACHER_LOGIN,
            {"username": "no-such-teacher", "password": "wrong-password"},
            format="json",
        )
        self.assertEqual(unknown.status_code, 401)
        self.assertEqual(unknown.data["error"]["code"], "invalid_credentials")

        missing = self.client.post(
            TEACHER_LOGIN, {"username": "teacher1"}, format="json"
        )
        self.assertEqual(missing.status_code, 400)
        self.assertEqual(missing.data["error"]["code"], "invalid_input")

    def test_inactive_teacher_cannot_login(self):
        """An inactive account is forbidden even with the right password."""
        Teacher.objects.create_user(
            username="inactive-teacher",
            password="Other@12345",
            is_active=False,
        )
        response = self.client.post(
            TEACHER_LOGIN,
            {"username": "inactive-teacher", "password": "Other@12345"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["error"]["code"], "account_inactive")

    # ------------------------------------------------------------------
    # Session lifecycle, refresh and revocation
    # ------------------------------------------------------------------
    def test_teacher_current_session_without_open_session(self):
        """A valid teacher token without a session sees classroom_session=null."""
        access = self._login()["access"]
        response = self.client.get(CURRENT_SESSION, **self._auth(access))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["role"], "teacher")
        self.assertIsNone(response.data["classroom_session"])
        self.assertIsNone(response.data["active_learner"])

    def test_child_current_session_and_role_restrictions(self):
        """A child token exposes only its own profile and cannot manage things."""
        access = self._login()["access"]
        session = self._open_session(access)
        selected = self._select_learner(access, learner_id=1)
        child_access = selected["access"]
        self.assertEqual(selected["role"], "child")

        current = self.client.get(CURRENT_SESSION, **self._auth(child_access))
        self.assertEqual(current.status_code, 200)
        self.assertEqual(current.data["role"], "child")
        self.assertEqual(current.data["active_learner"]["id"], 1)
        self.assertEqual(current.data["classroom_session"]["id"], session["id"])
        self.assertEqual(current.data["preferences"]["font_size"], 20)

        # Child tokens are refused where a teacher is required.
        listing = self.client.get(LEARNER_LIST, **self._auth(child_access))
        self.assertEqual(listing.status_code, 403)
        open_session = self.client.post(
            OPEN_SESSION, **self._auth(child_access)
        )
        self.assertEqual(open_session.status_code, 403)
        update = self.client.put(
            LEARNER_PREFS.format(learner_id=1),
            {"font_size": 24},
            format="json",
            **self._auth(child_access),
        )
        self.assertEqual(update.status_code, 403)
        create = self.client.post(
            LEARNER_LIST,
            {"display_name": "New Learner", "avatar_key": "owl"},
            format="json",
            **self._auth(child_access),
        )
        self.assertEqual(create.status_code, 403)

    def test_closing_session_invalidates_child_token(self):
        """Destroying the classroom session kills learner entry immediately."""
        access = self._login()["access"]
        self._open_session(access)
        child_access = self._select_learner(access, learner_id=1)["access"]

        closed = self.client.post(CLOSE_SESSION, **self._auth(access))
        self.assertEqual(closed.status_code, 200)
        self.assertFalse(closed.data["classroom_session"]["is_active"])

        child_read = self.client.get(
            LEARNER_PREFS.format(learner_id=1), **self._auth(child_access)
        )
        self.assertEqual(child_read.status_code, 401)

        teacher_list = self.client.get(LEARNER_LIST, **self._auth(access))
        self.assertEqual(teacher_list.status_code, 403)

        # Closing again is idempotent.
        again = self.client.post(CLOSE_SESSION, **self._auth(access))
        self.assertEqual(again.status_code, 200)
        self.assertIsNone(again.data["classroom_session"])

        current = self.client.get(CURRENT_SESSION, **self._auth(access))
        self.assertEqual(current.status_code, 200)
        self.assertIsNone(current.data["classroom_session"])

    def test_opening_new_session_invalidates_previous_child_token(self):
        """Only one classroom session is active; old child tokens stop working."""
        access = self._login()["access"]
        first_session = self._open_session(access)
        old_child_access = self._select_learner(access, learner_id=1)["access"]

        second_session = self._open_session(access)
        self.assertNotEqual(first_session["id"], second_session["id"])

        old_child_read = self.client.get(
            LEARNER_PREFS.format(learner_id=1), **self._auth(old_child_access)
        )
        self.assertEqual(old_child_read.status_code, 401)

        listing = self.client.get(LEARNER_LIST, **self._auth(access))
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(
            listing.data["classroom_session"]["id"], second_session["id"]
        )

    def test_logout_revokes_tokens_and_closes_session(self):
        """Logout invalidates access/refresh/child tokens and the session."""
        login = self._login()
        access = login["access"]
        refresh = login["refresh"]
        self._open_session(access)
        child_access = self._select_learner(access, learner_id=1)["access"]

        response = self.client.post(LOGOUT, **self._auth(access))
        self.assertEqual(response.status_code, 200)

        old_access = self.client.get(CURRENT_SESSION, **self._auth(access))
        self.assertEqual(old_access.status_code, 401)
        old_child = self.client.get(
            LEARNER_PREFS.format(learner_id=1), **self._auth(child_access)
        )
        self.assertEqual(old_child.status_code, 401)

        old_refresh = self.client.post(
            TOKEN_REFRESH, {"refresh": refresh}, format="json"
        )
        self.assertEqual(old_refresh.status_code, 401)
        self.assertFalse(ClassroomSession.objects.filter(is_active=True).exists())
        self.assertEqual(Teacher.objects.get(pk=1).token_version, 1)

    def test_refresh_returns_working_tokens(self):
        """A teacher refresh token can mint a new access token."""
        login = self._login()
        response = self.client.post(
            TOKEN_REFRESH, {"refresh": login["refresh"]}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["role"], "teacher")
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        current = self.client.get(
            CURRENT_SESSION, **self._auth(response.data["access"])
        )
        self.assertEqual(current.status_code, 200)
        self.assertEqual(current.data["role"], "teacher")

    def test_forged_access_token_is_rejected(self):
        """A token signed with the wrong key cannot be used."""
        access = self._login()["access"]
        claims = jwt.decode(access, options={"verify_signature": False})
        forged = jwt.encode(
            claims,
            "forged-key-for-tests-must-be-over-32-bytes-long",
            algorithm=settings.JWT_ALGORITHM,
        )
        response = self.client.get(CURRENT_SESSION, **self._auth(forged))
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.data["error"]["code"], "unauthorized")

    # ------------------------------------------------------------------
    # Cross-teacher isolation and learner management
    # ------------------------------------------------------------------
    def test_teacher_cannot_access_another_teachers_learner(self):
        """A teacher sees only own learners; another teacher's learner is 403."""
        other_teacher = Teacher.objects.create_user(
            username="teacher2", password="Other@12345"
        )
        other_learner = Learner.objects.create(
            teacher=other_teacher,
            display_name="Other Learner",
            avatar_key="owl",
        )
        access = self._login()["access"]
        self._open_session(access)

        listing = self.client.get(LEARNER_LIST, **self._auth(access))
        self.assertEqual(listing.status_code, 200)
        self.assertNotIn(other_learner.id, {row["id"] for row in listing.data["learners"]})

        denied = self.client.get(
            LEARNER_PREFS.format(learner_id=other_learner.id),
            **self._auth(access),
        )
        self.assertEqual(denied.status_code, 403)
        self.assertEqual(denied.data["error"]["code"], "forbidden")

        denied_select = self.client.post(
            LEARNER_SESSION,
            {"learner_id": other_learner.id},
            format="json",
            **self._auth(access),
        )
        self.assertEqual(denied_select.status_code, 403)
        self.assertEqual(denied_select.data["error"]["code"], "forbidden")

        # The owning teacher can read the same learner.
        other_access = self._login("teacher2", "Other@12345")["access"]
        allowed = self.client.get(
            LEARNER_PREFS.format(learner_id=other_learner.id),
            **self._auth(other_access),
        )
        self.assertEqual(allowed.status_code, 200)

    def test_learner_profile_create_update_and_default_preferences(self):
        """Teacher can create/patch learner profiles; duplicate avatars fail."""
        access = self._login()["access"]

        created = self.client.post(
            LEARNER_LIST,
            {"display_name": "New Learner", "avatar_key": "owl"},
            format="json",
            **self._auth(access),
        )
        self.assertEqual(created.status_code, 200)
        new_id = created.data["id"]
        preference = LearnerPreference.objects.get(learner_id=new_id)
        self.assertEqual(preference.font_size, 16)
        self.assertEqual(preference.speech_rate, 5)

        patched = self.client.patch(
            f"/api/learner/{new_id}",
            {"display_name": "Renamed Learner", "avatar_key": "tiger"},
            format="json",
            **self._auth(access),
        )
        self.assertEqual(patched.status_code, 200)
        self.assertEqual(patched.data["display_name"], "Renamed Learner")
        self.assertEqual(patched.data["avatar_key"], "tiger")

        duplicate = self.client.post(
            LEARNER_LIST,
            {"display_name": "Another", "avatar_key": "lion"},
            format="json",
            **self._auth(access),
        )
        self.assertEqual(duplicate.status_code, 400)
        self.assertEqual(duplicate.data["error"]["code"], "avatar_in_use")

        blank = self.client.post(
            LEARNER_LIST,
            {"display_name": "", "avatar_key": "bear"},
            format="json",
            **self._auth(access),
        )
        self.assertEqual(blank.status_code, 400)

    def test_preference_validation_rejects_out_of_range_values(self):
        """Preference ranges enforced by the API: 400, not a server error."""
        access = self._login()["access"]
        self._open_session(access)
        for payload in (
            {"font_size": 99},
            {"font_size": 5},
            {"speech_rate": 0},
            {"speech_rate": 11},
            {},
        ):
            with self.subTest(payload=payload):
                response = self.client.put(
                    LEARNER_PREFS.format(learner_id=1),
                    payload,
                    format="json",
                    **self._auth(access),
                )
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.data["error"]["code"], "invalid_input")

        # The failed updates must not have changed the stored values.
        preference = LearnerPreference.objects.get(learner_id=1)
        self.assertEqual(preference.font_size, 20)
        self.assertEqual(preference.speech_rate, 4)
