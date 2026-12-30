"""Teacher account model mapped to the Assignment 1 ``user`` table."""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models


class TeacherManager(BaseUserManager):
    """Manager that creates teachers with securely hashed passwords."""

    # The app package is literally named ``models`` (Development View). Django's
    # migration serializer would emit ``models.teacher.TeacherManager``, which
    # collides with ``django.db.models`` in the generated migration file, so the
    # manager is intentionally not serialized into migration state.
    use_in_migrations = False

    def create_user(self, username, password=None, **extra_fields):
        """Create and save a teacher, hashing the password (never plaintext)."""
        if not username:
            raise ValueError("The username must be set.")
        username = self.model.normalize_username(username)
        teacher = self.model(username=username, **extra_fields)
        if password:
            teacher.set_password(password)
        else:
            teacher.set_unusable_password()
        teacher.save(using=self._db)
        return teacher

    def create_superuser(self, username, password=None, **extra_fields):
        """Create a teacher account with the given credentials."""
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_staff", True)
        return self.create_user(username, password=password, **extra_fields)


class Teacher(AbstractBaseUser):
    """A teacher who signs in and authorizes a classroom session."""

    username = models.CharField(max_length=150, unique=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    # Incremented on logout so every JWT issued before logout becomes invalid.
    token_version = models.PositiveIntegerField(default=0)

    objects = TeacherManager()

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = []

    class Meta:
        db_table = "user"
        verbose_name = "teacher"
        verbose_name_plural = "teachers"
        ordering = ["username"]

    def __str__(self):
        return self.username

    def get_full_name(self):
        """Return the teacher's full name or username when names are empty."""
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name or self.username

    def get_short_name(self):
        """Return the teacher's first name or username."""
        return self.first_name or self.username
