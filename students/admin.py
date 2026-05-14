from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "last_name",
        "first_name",
        "school_class",
        "parent_phone",
        "status",
    )
    list_filter = ("status", "school_class")
    search_fields = ("first_name", "last_name", "parent_phone", "school_class__name")