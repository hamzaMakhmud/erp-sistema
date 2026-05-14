from django.contrib import admin
from .models import Teacher


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = (
        "last_name",
        "first_name",
        "phone",
        "is_class_teacher",
        "is_active",
    )

    list_filter = ("is_class_teacher", "is_active", "subjects", "classes")
    search_fields = ("first_name", "last_name", "phone")
    filter_horizontal = ("subjects", "classes")