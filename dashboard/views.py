from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Sum

from students.models import Student
from teachers.models import Teacher
from school_classes.models import SchoolClass
from scores.models import StudentResult
from parents.models import Parent
from attendance.models import Attendance
from payments.models import Payment


def landing_page(request):
    return render(request, "dashboard/landing.html")


@login_required
def dashboard_view(request):
    user = request.user
    context = {}

    if user.role in ["admin", "director"]:
        total_payable = Payment.objects.aggregate(Sum('payable_amount'))['payable_amount__sum'] or 0
        total_paid = Payment.objects.aggregate(Sum('paid_amount'))['paid_amount__sum'] or 0
        
        context = {
            "students_count": Student.objects.count(),
            "teachers_count": Teacher.objects.count(),
            "classes_count": SchoolClass.objects.count(),
            "results_count": StudentResult.objects.count(),

            "attendance_present": Attendance.objects.filter(status="present").count(),
            "attendance_absent": Attendance.objects.filter(status="absent").count(),
            "attendance_late": Attendance.objects.filter(status="late").count(),
            "attendance_excused": Attendance.objects.filter(status="excused").count(),
            
            # Payment statistics
            "total_payable": total_payable,
            "total_paid": total_paid,
            "total_remaining": total_payable - total_paid,
            "pending_payments": Payment.objects.filter(status="pending").count(),
        }

    elif user.role == "teacher":
        teacher = Teacher.objects.filter(user=user).first()

        students = Student.objects.none()
        results = StudentResult.objects.none()

        attendance_present = 0
        attendance_absent = 0
        attendance_late = 0
        attendance_excused = 0

        classes_count = 0
        subjects_count = 0

        if teacher:
            teacher_classes = teacher.classes.all()
            teacher_subjects = teacher.subjects.all()

            classes_count = teacher_classes.count()
            subjects_count = teacher_subjects.count()

            students = Student.objects.filter(
                school_class__in=teacher_classes
            ).select_related("school_class").distinct()

            results = StudentResult.objects.filter(
                student__school_class__in=teacher_classes,
                exam__subject__in=teacher_subjects
            ).distinct()

            attendance_present = Attendance.objects.filter(
                student__in=students,
                status="present"
            ).count()

            attendance_absent = Attendance.objects.filter(
                student__in=students,
                status="absent"
            ).count()

            attendance_late = Attendance.objects.filter(
                student__in=students,
                status="late"
            ).count()

            attendance_excused = Attendance.objects.filter(
                student__in=students,
                status="excused"
            ).count()

        context = {
            "students_count": students.count(),
            "results_count": results.count(),
            "classes_count": classes_count,
            "subjects_count": subjects_count,

            "attendance_present": attendance_present,
            "attendance_absent": attendance_absent,
            "attendance_late": attendance_late,
            "attendance_excused": attendance_excused,
        }

    elif user.role == "parent":
        parent = Parent.objects.filter(user=user).first()

        children = Student.objects.none()
        results = StudentResult.objects.none()
        children_stats = []

        attendance_present = 0
        attendance_absent = 0
        attendance_late = 0
        attendance_excused = 0

        if parent:
            children = parent.students.select_related("school_class").all()
            results = StudentResult.objects.filter(student__in=children)

            attendance_present = Attendance.objects.filter(
                student__in=children,
                status="present"
            ).count()

            attendance_absent = Attendance.objects.filter(
                student__in=children,
                status="absent"
            ).count()

            attendance_late = Attendance.objects.filter(
                student__in=children,
                status="late"
            ).count()

            attendance_excused = Attendance.objects.filter(
                student__in=children,
                status="excused"
            ).count()

            for child in children:
                child_results = StudentResult.objects.filter(student=child)

                if child_results.exists():
                    total_percentage = 0

                    for result in child_results:
                        total_percentage += result.percentage

                    average = total_percentage / child_results.count()
                else:
                    average = 0

                children_stats.append({
                    "child": child,
                    "average": round(average, 1),
                    "results_count": child_results.count(),
                })

        context = {
            "children": children,
            "children_stats": children_stats,
            "children_count": children.count(),
            "results_count": results.count(),

            "attendance_present": attendance_present,
            "attendance_absent": attendance_absent,
            "attendance_late": attendance_late,
            "attendance_excused": attendance_excused,
        }

    elif user.role == "accountant":
        total_payable = Payment.objects.aggregate(Sum('payable_amount'))['payable_amount__sum'] or 0
        total_paid = Payment.objects.aggregate(Sum('paid_amount'))['paid_amount__sum'] or 0
        
        context = {
            "students_count": Student.objects.count(),
            "teachers_count": Teacher.objects.count(),
            "classes_count": SchoolClass.objects.count(),
            "results_count": StudentResult.objects.count(),

            "attendance_present": Attendance.objects.filter(status="present").count(),
            "attendance_absent": Attendance.objects.filter(status="absent").count(),
            "attendance_late": Attendance.objects.filter(status="late").count(),
            "attendance_excused": Attendance.objects.filter(status="excused").count(),
            
            # Payment statistics
            "total_payable": total_payable,
            "total_paid": total_paid,
            "total_remaining": total_payable - total_paid,
            "pending_payments": Payment.objects.filter(status="pending").count(),
            "paid_payments": Payment.objects.filter(status="paid").count(),
        }

    role_pages = {
        "admin": "dashboard/admin.html",
        "director": "dashboard/director.html",
        "teacher": "dashboard/teacher.html",
        "parent": "dashboard/parent.html",
        "student": "dashboard/student.html",
        "accountant": "dashboard/accountant.html",
    }

    template_name = role_pages.get(user.role, "dashboard/index.html")

    return render(request, template_name, context)