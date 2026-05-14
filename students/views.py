from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from openpyxl import load_workbook

from .models import Student
from school_classes.models import SchoolClass
from teachers.models import Teacher


def can_manage_student(user, student):
    if user.role in ["admin", "director"]:
        return True

    if user.role == "teacher":
        if student.school_class and student.school_class.teacher_name:
            return (
                user.get_full_name().strip().lower()
                == student.school_class.teacher_name.strip().lower()
            )

    return False


@login_required
def student_list(request):
    query = request.GET.get("q", "")
    class_id = request.GET.get("class_id", "")
    status = request.GET.get("status", "")

    if request.user.role == "teacher":
        teacher = Teacher.objects.filter(user=request.user).first()

        if teacher:
            students = Student.objects.filter(
                school_class__in=teacher.classes.all()
            ).select_related("school_class").distinct()
            classes = teacher.classes.all()
        else:
            students = Student.objects.none()
            classes = SchoolClass.objects.none()
    else:
        students = Student.objects.select_related("school_class").all()
        classes = SchoolClass.objects.all()

    total_students = students.count()
    active_students = students.filter(status="active").count()
    inactive_students = students.filter(status="inactive").count()
    graduated_students = students.filter(status="graduated").count()

    if query:
        students = students.filter(
            Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(parent_full_name__icontains=query)
            | Q(parent_phone__icontains=query)
            | Q(school_class__name__icontains=query)
        )

    if class_id:
        students = students.filter(school_class_id=class_id)

    if status:
        students = students.filter(status=status)

    paginator = Paginator(students, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "students/list.html", {
        "students": page_obj,
        "page_obj": page_obj,
        "classes": classes,
        "query": query,
        "class_id": class_id,
        "status": status,
        "total_students": total_students,
        "active_students": active_students,
        "inactive_students": inactive_students,
        "graduated_students": graduated_students,
    })


@login_required
def student_create(request):
    classes = SchoolClass.objects.all()

    if request.method == "POST":
        school_class_id = request.POST.get("school_class")

        Student.objects.create(
            first_name=request.POST.get("first_name"),
            last_name=request.POST.get("last_name"),
            birth_date=request.POST.get("birth_date") or None,
            school_class_id=school_class_id or None,
            parent_full_name=request.POST.get("parent_full_name"),
            parent_phone=request.POST.get("parent_phone"),
            address=request.POST.get("address"),
            status=request.POST.get("status") or "active",
        )

        return redirect("student_list")

    return render(request, "students/form.html", {
        "student": None,
        "classes": classes,
        "title": "O‘quvchi qo‘shish",
    })


@login_required
def student_detail(request, pk):
    from scores.models import StudentResult
    from attendance.models import Attendance

    student = get_object_or_404(
        Student.objects.select_related("school_class"),
        pk=pk
    )

    results = StudentResult.objects.select_related(
        "exam",
        "exam__subject"
    ).filter(student=student).order_by("-id")

    attendances = Attendance.objects.filter(
        student=student
    ).order_by("-date")

    total_results = results.count()

    if total_results > 0:
        percentages = [item.percentage for item in results]
        average_percentage = round(sum(percentages) / len(percentages), 1)
        highest_percentage = max(percentages)
    else:
        average_percentage = 0
        highest_percentage = 0

    return render(request, "students/detail.html", {
        "student": student,
        "total_results": total_results,
        "average_percentage": average_percentage,
        "highest_percentage": highest_percentage,
        "present_count": attendances.filter(status="present").count(),
        "absent_count": attendances.filter(status="absent").count(),
        "late_count": attendances.filter(status="late").count(),
        "excused_count": attendances.filter(status="excused").count(),
        "latest_results": results[:5],
        "latest_attendances": attendances[:10],
    })


@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    classes = SchoolClass.objects.all()

    if not can_manage_student(request.user, student):
        messages.error(request, "Sizda bu o‘quvchini tahrirlash huquqi yo‘q.")
        return redirect("student_detail", pk=student.pk)

    if request.method == "POST":
        school_class_id = request.POST.get("school_class")

        student.first_name = request.POST.get("first_name")
        student.last_name = request.POST.get("last_name")
        student.birth_date = request.POST.get("birth_date") or None
        student.school_class_id = school_class_id or None
        student.parent_full_name = request.POST.get("parent_full_name")
        student.parent_phone = request.POST.get("parent_phone")
        student.address = request.POST.get("address")
        student.status = request.POST.get("status") or "active"
        student.save()

        return redirect("student_detail", pk=student.pk)

    return render(request, "students/form.html", {
        "student": student,
        "classes": classes,
        "title": "O‘quvchini tahrirlash",
    })


@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == "POST":
        student.delete()
        return redirect("student_list")

    return render(request, "students/delete.html", {
        "student": student,
    })


@login_required
def student_import_excel(request):
    if request.method == "POST":
        excel_file = request.FILES.get("excel_file")

        if not excel_file:
            messages.error(request, "Excel fayl yuklanmadi.")
            return redirect("student_import_excel")

        wb = load_workbook(excel_file)
        sheet = wb.active

        name_col_index = None
        class_name = "Noma'lum sinf"

        for cell in sheet[1]:
            value = str(cell.value or "").lower()

            if "ism" in value and "fam" in value:
                name_col_index = cell.column - 1

                next_cell = sheet.cell(row=1, column=cell.column + 1).value
                if next_cell:
                    class_name = str(next_cell).replace("[", "").replace("]", "").strip()
                break

        if name_col_index is None:
            messages.error(request, "Excelda 'Ism Familiya' ustuni topilmadi.")
            return redirect("student_import_excel")

        school_class, _ = SchoolClass.objects.get_or_create(name=class_name)

        created_count = 0
        skipped_count = 0

        for row in sheet.iter_rows(min_row=2, values_only=True):
            full_name = row[name_col_index]

            if not full_name:
                skipped_count += 1
                continue

            full_name = str(full_name).strip()

            if not full_name or full_name.isdigit():
                skipped_count += 1
                continue

            parts = full_name.split()

            if len(parts) >= 2:
                last_name = parts[0]
                first_name = " ".join(parts[1:])
            else:
                last_name = full_name
                first_name = ""

            Student.objects.create(
                last_name=last_name,
                first_name=first_name,
                school_class=school_class,
                parent_full_name="",
                parent_phone="",
                address="",
                status="active",
            )

            created_count += 1

        messages.success(
            request,
            f"{created_count} ta o‘quvchi import qilindi. O‘tkazib yuborilgan: {skipped_count}"
        )

        return redirect("student_list")

    return render(request, "students/import.html")