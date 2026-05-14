from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from scores.models import Subject
from school_classes.models import SchoolClass
from .models import Teacher
from django.core.paginator import Paginator
from django.db.models import Q

User = get_user_model()

@login_required
def teacher_list(request):
    query = request.GET.get("q", "")
    status = request.GET.get("status", "")
    subject_id = request.GET.get("subject_id", "")
    class_id = request.GET.get("class_id", "")

    if request.user.role == "teacher":
        teachers = Teacher.objects.filter(user=request.user).prefetch_related("subjects", "classes")
    else:
        teachers = Teacher.objects.prefetch_related("subjects", "classes").all()

    total_teachers = teachers.count()
    active_teachers = teachers.filter(is_active=True).count()
    inactive_teachers = teachers.filter(is_active=False).count()
    class_teachers = teachers.filter(is_class_teacher=True).count()

    if query:
        teachers = teachers.filter(
            Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(phone__icontains=query)
            | Q(subjects__name__icontains=query)
            | Q(classes__name__icontains=query)
        ).distinct()

    if status == "active":
        teachers = teachers.filter(is_active=True)
    elif status == "inactive":
        teachers = teachers.filter(is_active=False)

    if subject_id:
        teachers = teachers.filter(subjects__id=subject_id).distinct()

    if class_id:
        teachers = teachers.filter(classes__id=class_id).distinct()

    subjects = Subject.objects.filter(is_active=True)
    classes = SchoolClass.objects.all()

    paginator = Paginator(teachers, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "teachers/list.html", {
        "teachers": page_obj,
        "page_obj": page_obj,
        "query": query,
        "status": status,
        "subject_id": subject_id,
        "class_id": class_id,
        "subjects": subjects,
        "classes": classes,
        "total_teachers": total_teachers,
        "active_teachers": active_teachers,
        "inactive_teachers": inactive_teachers,
        "class_teachers": class_teachers,
    })
@login_required
def teacher_create(request):
    subjects = Subject.objects.filter(is_active=True)
    classes = SchoolClass.objects.all()

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = None
        if username and password:
            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=request.POST.get("first_name"),
                last_name=request.POST.get("last_name"),
                role="teacher",
            )

        teacher = Teacher.objects.create(
            user=user,
            first_name=request.POST.get("first_name"),
            last_name=request.POST.get("last_name"),
            phone=request.POST.get("phone"),
            is_class_teacher=bool(request.POST.get("is_class_teacher")),
            is_active=bool(request.POST.get("is_active")),
        )

        teacher.subjects.set(request.POST.getlist("subjects"))
        teacher.classes.set(request.POST.getlist("classes"))

        return redirect("teacher_list")

    return render(request, "teachers/form.html", {
        "teacher": None,
        "subjects": subjects,
        "classes": classes,
        "title": "Ustoz qo‘shish"
    })

@login_required
def teacher_detail(request, pk):
    teacher = get_object_or_404(
        Teacher.objects.prefetch_related("subjects", "classes"),
        pk=pk
    )

    return render(request, "teachers/detail.html", {
        "teacher": teacher
    })


@login_required
def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    subjects = Subject.objects.filter(is_active=True)
    classes = SchoolClass.objects.all()

    if request.method == "POST":
        teacher.first_name = request.POST.get("first_name")
        teacher.last_name = request.POST.get("last_name")
        teacher.phone = request.POST.get("phone")
        teacher.is_class_teacher = bool(request.POST.get("is_class_teacher"))
        teacher.is_active = bool(request.POST.get("is_active"))

        username = request.POST.get("username")
        password = request.POST.get("password")

        if teacher.user:
            teacher.user.username = username or teacher.user.username
            teacher.user.first_name = teacher.first_name
            teacher.user.last_name = teacher.last_name
            teacher.user.role = "teacher"

            if password:
                teacher.user.set_password(password)

            teacher.user.save()
        elif username and password:
            teacher.user = User.objects.create_user(
                username=username,
                password=password,
                first_name=teacher.first_name,
                last_name=teacher.last_name,
                role="teacher",
            )

        teacher.save()

        teacher.subjects.set(request.POST.getlist("subjects"))
        teacher.classes.set(request.POST.getlist("classes"))

        return redirect("teacher_detail", pk=teacher.pk)

    return render(request, "teachers/form.html", {
        "teacher": teacher,
        "subjects": subjects,
        "classes": classes,
        "title": "Ustozni tahrirlash"
    })

@login_required
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)

    if request.method == "POST":
        teacher.delete()
        return redirect("teacher_list")

    return render(request, "teachers/delete.html", {"teacher": teacher})