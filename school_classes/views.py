from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import render, redirect, get_object_or_404
from openpyxl import load_workbook

from .models import SchoolClass


@login_required
def class_list(request):
    query = request.GET.get("q", "")

    classes = SchoolClass.objects.annotate(
        students_count=Count("students")
    )

    if query:
        classes = classes.filter(
            Q(name__icontains=query)
            | Q(teacher_name__icontains=query)
            | Q(room__icontains=query)
            | Q(description__icontains=query)
        )

    total_classes = classes.count()
    classes_with_students = classes.filter(students_count__gt=0).count()
    empty_classes = classes.filter(students_count=0).count()
    total_students_in_classes = sum(item.students_count for item in classes)

    paginator = Paginator(classes, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "school_classes/list.html", {
        "classes": page_obj,
        "page_obj": page_obj,
        "query": query,
        "total_classes": total_classes,
        "classes_with_students": classes_with_students,
        "empty_classes": empty_classes,
        "total_students_in_classes": total_students_in_classes,
    })


@login_required
def class_create(request):
    if request.method == "POST":
        SchoolClass.objects.create(
            name=request.POST.get("name"),
            teacher_name=request.POST.get("teacher_name"),
            room=request.POST.get("room"),
            description=request.POST.get("description"),
        )

        messages.success(request, "Sinf muvaffaqiyatli qo‘shildi.")
        return redirect("class_list")

    return render(request, "school_classes/form.html", {
        "school_class": None,
        "title": "Sinf qo‘shish"
    })


@login_required
def class_update(request, pk):
    school_class = get_object_or_404(SchoolClass, pk=pk)

    if request.method == "POST":
        school_class.name = request.POST.get("name")
        school_class.teacher_name = request.POST.get("teacher_name")
        school_class.room = request.POST.get("room")
        school_class.description = request.POST.get("description")
        school_class.save()

        messages.success(request, "Sinf ma’lumotlari yangilandi.")
        return redirect("class_list")

    return render(request, "school_classes/form.html", {
        "school_class": school_class,
        "title": "Sinfni tahrirlash"
    })


@login_required
def class_delete(request, pk):
    school_class = get_object_or_404(SchoolClass, pk=pk)

    if request.method == "POST":
        school_class.delete()
        messages.success(request, "Sinf o‘chirildi.")
        return redirect("class_list")

    return render(request, "school_classes/delete.html", {
        "school_class": school_class
    })


@login_required
def class_import_excel(request):
    if request.method == "POST":
        excel_file = request.FILES.get("excel_file")

        if not excel_file:
            messages.error(request, "Excel fayl yuklanmadi.")
            return redirect("class_import_excel")

        wb = load_workbook(excel_file)
        sheet = wb.active

        created_count = 0
        updated_count = 0

        for row in sheet.iter_rows(min_row=2, values_only=True):
            name, teacher_name, room, description = row[:4]

            if not name:
                continue

            obj, created = SchoolClass.objects.update_or_create(
                name=str(name).strip(),
                defaults={
                    "teacher_name": teacher_name or "",
                    "room": room or "",
                    "description": description or "",
                }
            )

            if created:
                created_count += 1
            else:
                updated_count += 1

        messages.success(
            request,
            f"Import tugadi. Yangi: {created_count}, Yangilangan: {updated_count}"
        )
        return redirect("class_list")

    return render(request, "school_classes/import.html")