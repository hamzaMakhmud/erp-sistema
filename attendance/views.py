from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render, redirect

from students.models import Student
from school_classes.models import SchoolClass
from teachers.models import Teacher
from parents.models import Parent
from .models import Attendance


@login_required
def attendance_list(request):
    selected_class = request.GET.get("class", "")
    selected_date = request.GET.get("date", "")
    selected_status = request.GET.get("status", "")

    attendances = Attendance.objects.select_related(
        "student",
        "student__school_class"
    ).all()

    if request.user.role == "teacher":
        teacher = Teacher.objects.filter(user=request.user).first()

        if teacher:
            classes = teacher.classes.all()
            attendances = attendances.filter(
                student__school_class__in=classes
            )
        else:
            classes = SchoolClass.objects.none()
            attendances = Attendance.objects.none()

    elif request.user.role == "parent":
        parent = Parent.objects.filter(user=request.user).first()

        if parent:
            children = parent.students.all()
            classes = SchoolClass.objects.filter(
                students__in=children
            ).distinct()

            attendances = attendances.filter(
                student__in=children
            )
        else:
            classes = SchoolClass.objects.none()
            attendances = Attendance.objects.none()

    else:
        classes = SchoolClass.objects.all()

    if selected_class:
        attendances = attendances.filter(
            student__school_class_id=selected_class
        )

    if selected_date:
        attendances = attendances.filter(
            date=selected_date
        )

    if selected_status:
        attendances = attendances.filter(
            status=selected_status
        )

    total_attendance = attendances.count()
    present_count = attendances.filter(status="present").count()
    absent_count = attendances.filter(status="absent").count()
    late_count = attendances.filter(status="late").count()
    excused_count = attendances.filter(status="excused").count()

    attendances = attendances.order_by("-date", "student__last_name")

    paginator = Paginator(attendances, 30)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "attendance/list.html", {
        "attendances": page_obj,
        "page_obj": page_obj,
        "classes": classes,
        "selected_class": selected_class,
        "selected_date": selected_date,
        "selected_status": selected_status,
        "total_attendance": total_attendance,
        "present_count": present_count,
        "absent_count": absent_count,
        "late_count": late_count,
        "excused_count": excused_count,
    })


@login_required
def attendance_create(request):
    if request.user.role == "parent":
        messages.error(request, "Ota-ona davomat kirita olmaydi.")
        return redirect("attendance_list")

    selected_class = request.GET.get("class")
    selected_date = request.GET.get("date") or str(date.today())

    if request.user.role == "teacher":
        teacher = Teacher.objects.filter(user=request.user).first()

        if teacher:
            classes = teacher.classes.all()
        else:
            classes = SchoolClass.objects.none()
    else:
        classes = SchoolClass.objects.all()

    students = Student.objects.none()

    if selected_class:
        students = Student.objects.filter(
            school_class_id=selected_class
        ).select_related("school_class")

        if request.user.role == "teacher":
            teacher = Teacher.objects.filter(user=request.user).first()

            if not teacher or not teacher.classes.filter(id=selected_class).exists():
                messages.error(request, "Siz bu sinfga davomat kirita olmaysiz.")
                return redirect("attendance_create")

            students = students.filter(
                school_class__in=teacher.classes.all()
            )

    if request.method == "POST":
        class_id = request.POST.get("class")
        attendance_date = request.POST.get("date")

        if request.user.role == "teacher":
            teacher = Teacher.objects.filter(user=request.user).first()

            if not teacher or not teacher.classes.filter(id=class_id).exists():
                messages.error(request, "Siz bu sinfga davomat saqlay olmaysiz.")
                return redirect("attendance_create")

        students = Student.objects.filter(
            school_class_id=class_id
        ).select_related("school_class")

        if request.user.role == "teacher":
            students = students.filter(
                school_class__in=teacher.classes.all()
            )

        for student in students:
            status = request.POST.get(f"status_{student.id}") or "present"
            note = request.POST.get(f"note_{student.id}") or ""

            Attendance.objects.update_or_create(
                student=student,
                date=attendance_date,
                defaults={
                    "status": status,
                    "note": note,
                }
            )

        messages.success(request, "Davomat muvaffaqiyatli saqlandi.")
        return redirect("attendance_list")

    return render(request, "attendance/form.html", {
        "classes": classes,
        "students": students,
        "selected_class": selected_class,
        "selected_date": selected_date,
    })


@login_required
def parent_attendance(request):
    parent = Parent.objects.filter(user=request.user).first()
    attendances = Attendance.objects.none()

    if parent:
        attendances = Attendance.objects.select_related(
            "student",
            "student__school_class"
        ).filter(
            student__in=parent.students.all()
        ).order_by("-date")

    return render(request, "attendance/parent_attendance.html", {
        "attendances": attendances
    })