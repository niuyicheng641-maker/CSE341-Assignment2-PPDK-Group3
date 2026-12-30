"""Hosted configuration and one-time demo setup. No remote database is contacted."""
from io import StringIO
import os
import runpy
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured
from django.core.management import call_command, CommandError
from django.test import SimpleTestCase, TestCase

from models.learner import Learner
from models.learning import Activity
from models.teacher import Teacher


class CloudSettingsTests(SimpleTestCase):
    def load(self, **changes):
        env = {
            "DJANGO_SECRET_KEY": "a" * 60,
            "JWT_SIGNING_KEY": "b" * 50,
            "DATABASE_URL": "postgresql://example.invalid/classroom",
            "VERCEL_URL": "demo.example.invalid",
        }
        with patch.dict(os.environ, env | changes, clear=True):
            return runpy.run_module("config.cloud")

    def test_hosted_settings_require_database_hostname_and_separate_keys(self):
        cases = [
            {"DATABASE_URL": ""}, {"DATABASE_URL": "sqlite:///db.sqlite3"},
            {"VERCEL_URL": ""}, {"DJANGO_ALLOWED_HOSTS": "*"},
            {"DJANGO_SECRET_KEY": ""}, {"JWT_SIGNING_KEY": "a" * 60},
        ]
        for case in cases:
            with self.subTest(setting=next(iter(case))), self.assertRaises(ImproperlyConfigured):
                self.load(**case)

    def test_preview_and_production_use_exact_hosts_and_pool_safe_queries(self):
        config = self.load(
            VERCEL_URL="build-42.example.invalid",
            VERCEL_BRANCH_URL="review.example.invalid",
            VERCEL_PROJECT_PRODUCTION_URL="classroom.example.invalid",
            DJANGO_ALLOWED_HOSTS="classroom.example.invalid,another.example.invalid",
            DATABASE_URL="postgresql://db.example.invalid:6543/postgres?sslmode=verify-full",
        )
        self.assertEqual(config["ALLOWED_HOSTS"], [
            "classroom.example.invalid", "another.example.invalid",
            "build-42.example.invalid", "review.example.invalid",
        ])
        options = config["DATABASES"]["default"]["OPTIONS"]
        self.assertEqual(options["sslmode"], "verify-full")
        self.assertIsNone(options["prepare_threshold"])
        self.assertIn("django.middleware.csrf.CsrfViewMiddleware", config["MIDDLEWARE"])

    def test_tls_connection_pool_and_approved_host(self):
        config = self.load(DJANGO_DEBUG="1", DATABASE_URL="postgresql://example.invalid/db?sslmode=disable")
        db = config["DATABASES"]["default"]
        self.assertFalse(config["DEBUG"])
        self.assertEqual(config["ALLOWED_HOSTS"], ["demo.example.invalid"])
        self.assertEqual(db["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(db["OPTIONS"]["sslmode"], "require")
        self.assertTrue(db["DISABLE_SERVER_SIDE_CURSORS"])
        self.assertEqual(db["CONN_MAX_AGE"], 0)


class ClassroomSetupTests(TestCase):
    def prepare(self, username):
        call_command("prepare_classroom", username=username, stdout=StringIO())

    def test_new_classroom_cannot_be_overwritten(self):
        with patch("getpass.getpass", return_value="test-only-0123456789"):
            self.prepare("assessor")
            with self.assertRaises(CommandError):
                self.prepare("another")
        self.assertEqual(list(Teacher.objects.values_list("username", flat=True)), ["assessor"])
        self.assertTrue(Teacher.objects.get().check_password("test-only-0123456789"))
        self.assertEqual(Learner.objects.count(), 3)
        self.assertTrue(Learner.objects.get(display_name="Aiman").preference.high_contrast)
        self.assertEqual(Activity.objects.count(), 21)

    def test_invalid_setup_does_not_create_partial_data(self):
        with self.assertRaises(CommandError):
            self.prepare("teacher1")
        with patch("getpass.getpass", side_effect=["test-only-0123456789", "no match"]):
            with self.assertRaises(CommandError):
                self.prepare("assessor")
        self.assertFalse(Teacher.objects.exists())
        self.assertFalse(Activity.objects.exists())
