from django.conf import settings
from django.db import models

from students.models import Student


class Parent(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="parent_profile",
        blank=True,
        null=True,
    )

    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=30)

    students = models.ManyToManyField(
        Student,
        blank=True,
        related_name="parents"
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name