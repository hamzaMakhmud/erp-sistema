from django.conf import settings
from django.db import models

from scores.models import Subject
from school_classes.models import SchoolClass


class Teacher(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="teacher_profile",
        blank=True,
        null=True,
    )

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    subjects = models.ManyToManyField(
        Subject,
        blank=True,
        related_name="teachers"
    )

    classes = models.ManyToManyField(
        SchoolClass,
        blank=True,
        related_name="teachers"
    )

    phone = models.CharField(max_length=30, blank=True, null=True)
    is_class_teacher = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

    @property
    def full_name(self):
        return f"{self.last_name} {self.first_name}"