from django.db import models


class SchoolClass(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    teacher_name = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )

    room = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name