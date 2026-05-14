from django.db import models
from school_classes.models import SchoolClass


class Student(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "active", "Faol"
        INACTIVE = "inactive", "Nofaol"
        GRADUATED = "graduated", "Bitirgan"

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    birth_date = models.DateField(
        blank=True,
        null=True
    )

    group_name = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="students"
    )

    parent_full_name = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )

    parent_phone = models.CharField(
        max_length=30,
        blank=True,
        null=True
    )

    address = models.TextField(
        blank=True,
        null=True
    )

    
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.last_name} {self.first_name}"