"""Initialise a fresh hosted demonstration database without local fixture credentials."""
import getpass
from django.core.management import BaseCommand, CommandError, call_command
from django.db import transaction
from models.teacher import Teacher
from models.learner import Learner
from models.learner_preference import LearnerPreference
from models.learning import Activity


class Command(BaseCommand):
    help = "Load the activity catalogue and create a fictional classroom on an empty database."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)

    @transaction.atomic
    def handle(self, *args, **options):
        username = options["username"].strip()
        if not username or len(username) > 150 or username.lower() == "teacher1":
            raise CommandError("Choose a new demonstration username distinct from the local fixture.")
        if Teacher.objects.exists() or Learner.objects.exists() or Activity.objects.exists():
            raise CommandError("This database already contains classroom data. Nothing was changed.")
        password = getpass.getpass("New demo password (at least 16 characters): ")
        if len(password) < 16 or password == username or password != getpass.getpass("Repeat demo password: "):
            raise CommandError("Use matching passwords of at least 16 characters.")
        call_command("loaddata", "activities", verbosity=0)
        teacher = Teacher.objects.create_user(username, password, first_name="Cikgu", last_name="Aisyah")
        for name, avatar, size, contrast, speech, rate in [
            ("Aiman", "lion", 20, True, True, 4), ("Siti", "panda", 16, False, True, 5),
            ("Mei Ling", "fox", 24, True, False, 3),
        ]:
            learner = Learner.objects.create(teacher=teacher, display_name=name, avatar_key=avatar)
            LearnerPreference.objects.create(learner=learner, font_size=size, high_contrast=contrast,
                                             speech_enabled=speech, speech_rate=rate)
        self.stdout.write(self.style.SUCCESS("Created one demonstration teacher and three fictional learners."))
