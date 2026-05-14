from django.db import models
from students.models import Student


class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=30, unique=True, blank=True, null=True)
    max_score = models.PositiveIntegerField(default=100)
    default_question_score = models.DecimalField(max_digits=6, decimal_places=2, default=4)
    color = models.CharField(max_length=30, default="#49ff9a")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
    
class Exam(models.Model):
    class Month(models.IntegerChoices):
        JANUARY = 1, "Yanvar"
        FEBRUARY = 2, "Fevral"
        MARCH = 3, "Mart"
        APRIL = 4, "Aprel"
        MAY = 5, "May"
        JUNE = 6, "Iyun"
        JULY = 7, "Iyul"
        AUGUST = 8, "Avgust"
        SEPTEMBER = 9, "Sentabr"
        OCTOBER = 10, "Oktabr"
        NOVEMBER = 11, "Noyabr"
        DECEMBER = 12, "Dekabr"

    title = models.CharField(max_length=150)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="exams")
    month = models.PositiveSmallIntegerField(choices=Month.choices)
    year = models.PositiveIntegerField(default=2026)

    total_questions = models.PositiveIntegerField(default=25)
    score_per_question = models.DecimalField(max_digits=6, decimal_places=2, default=4)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-year", "-month", "subject__name"]

    @property
    def max_score(self):
        return self.total_questions * self.score_per_question

    def __str__(self):
        return f"{self.title} - {self.subject.name}"


class StudentResult(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="results")
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="exam_results")

    correct_answers = models.PositiveIntegerField(default=0)
    comment = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("exam", "student")
        ordering = ["exam", "student__last_name"]

    @property
    def calculated_score(self):
        return self.correct_answers * self.exam.score_per_question

    @property
    def percentage(self):
        if self.exam.max_score == 0:
            return 0
        return round((self.calculated_score / self.exam.max_score) * 100, 2)

    @property
    def wrong_answers(self):
        return max(self.exam.total_questions - self.correct_answers, 0)

    def __str__(self):
        return f"{self.student} - {self.exam} - {self.calculated_score}"