from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from students.models import Student
from teachers.models import Teacher
from school_classes.models import SchoolClass
from scores.models import StudentResult, Subject
from attendance.models import Attendance


@login_required
def report_dashboard(request):
    students_count = Student.objects.count()
    teachers_count = Teacher.objects.count()
    classes_count = SchoolClass.objects.count()
    results_count = StudentResult.objects.count()

    attendance_present = Attendance.objects.filter(status="present").count()
    attendance_absent = Attendance.objects.filter(status="absent").count()
    attendance_late = Attendance.objects.filter(status="late").count()
    attendance_excused = Attendance.objects.filter(status="excused").count()

    all_results = StudentResult.objects.select_related(
        "student",
        "exam",
        "exam__subject"
    )

    total_percentage = 0
    result_counter = 0

    for result in all_results:
        total_percentage += result.percentage
        result_counter += 1

    average_percentage = round(total_percentage / result_counter, 1) if result_counter else 0

    student_stats = []

    for student in Student.objects.select_related("school_class").all():
        results = StudentResult.objects.filter(student=student)

        if results.exists():
            total = 0

            for result in results:
                total += result.percentage

            average = total / results.count()

            student_stats.append({
                "student": student,
                "average": round(average, 1),
                "results_count": results.count(),
            })

    student_stats.sort(key=lambda item: item["average"], reverse=True)

    subject_stats = []

    for subject in Subject.objects.all():
        subject_results = StudentResult.objects.filter(exam__subject=subject)

        if subject_results.exists():
            total = 0

            for result in subject_results:
                total += result.percentage

            average = total / subject_results.count()
        else:
            average = 0

        subject_stats.append({
            "subject": subject,
            "results_count": subject_results.count(),
            "average": round(average, 1),
        })

    subject_stats.sort(key=lambda item: item["average"], reverse=True)

    class_stats = []

    for school_class in SchoolClass.objects.all():
        students = Student.objects.filter(school_class=school_class)
        student_results = StudentResult.objects.filter(student__in=students)

        if student_results.exists():
            total = 0

            for result in student_results:
                total += result.percentage

            average = total / student_results.count()
        else:
            average = 0

        class_stats.append({
            "class": school_class,
            "students_count": students.count(),
            "average": round(average, 1),
        })

    class_stats.sort(key=lambda item: item["average"], reverse=True)

    top_students = student_stats[:5]
    low_students = student_stats[-5:]

    return render(request, "reports/dashboard.html", {
        "students_count": students_count,
        "teachers_count": teachers_count,
        "classes_count": classes_count,
        "results_count": results_count,
        "average_percentage": average_percentage,

        "attendance_present": attendance_present,
        "attendance_absent": attendance_absent,
        "attendance_late": attendance_late,
        "attendance_excused": attendance_excused,

        "top_students": top_students,
        "low_students": low_students,
        "class_stats": class_stats,
        "subject_stats": subject_stats,
    })