from django.contrib import admin
from .models import Subject, Exam, StudentResult


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "max_score")
    search_fields = ("name",)


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "month", "year", "total_questions", "score_per_question", "max_score")
    list_filter = ("subject", "month", "year")
    search_fields = ("title", "subject__name")


@admin.register(StudentResult)
class StudentResultAdmin(admin.ModelAdmin):
    list_display = ("student", "exam", "correct_answers", "calculated_score", "percentage")
    list_filter = ("exam__subject", "exam__month", "exam__year")
    search_fields = ("student__first_name", "student__last_name")