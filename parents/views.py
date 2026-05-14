from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from students.models import Student
from scores.models import StudentResult
from attendance.models import Attendance
from .models import Parent


User = get_user_model()


@login_required
def parent_list(request):
    if request.user.role in ["admin", "director"]:
        parents = Parent.objects.prefetch_related("students").all()
    else:
        parents = Parent.objects.none()

    return render(request, "parents/list.html", {
        "parents": parents
    })


@login_required
def parent_create(request):
    students = Student.objects.select_related("school_class").all()

    if request.method == "POST":
        full_name = request.POST.get("full_name")
        phone = request.POST.get("phone")
        username = request.POST.get("username")
        password = request.POST.get("password")
        selected_students = request.POST.getlist("students")

        user = None

        if username and password:
            if User.objects.filter(username=username).exists():
                messages.error(request, "Bu username allaqachon mavjud.")
                return redirect("parent_create")

            user = User.objects.create_user(
                username=username,
                password=password,
                role="parent",
            )

        parent = Parent.objects.create(
            user=user,
            full_name=full_name,
            phone=phone,
            is_active=bool(request.POST.get("is_active")),
        )

        parent.students.set(selected_students)

        messages.success(request, "Ota-ona muvaffaqiyatli qo‘shildi.")
        return redirect("parent_list")

    return render(request, "parents/form.html", {
        "parent": None,
        "students": students,
        "title": "Ota-ona qo‘shish",
    })


@login_required
def parent_detail(request, pk):
    parent = get_object_or_404(
        Parent.objects.prefetch_related("students"),
        pk=pk
    )

    return render(request, "parents/detail.html", {
        "parent": parent
    })


@login_required
def parent_update(request, pk):
    parent = get_object_or_404(Parent, pk=pk)
    students = Student.objects.select_related("school_class").all()

    if request.method == "POST":
        parent.full_name = request.POST.get("full_name")
        parent.phone = request.POST.get("phone")
        parent.is_active = bool(request.POST.get("is_active"))

        username = request.POST.get("username")
        password = request.POST.get("password")
        selected_students = request.POST.getlist("students")

        if parent.user:
            if username and username != parent.user.username:
                if User.objects.filter(username=username).exclude(id=parent.user.id).exists():
                    messages.error(request, "Bu username allaqachon mavjud.")
                    return redirect("parent_update", pk=parent.pk)

                parent.user.username = username

            parent.user.role = "parent"

            if password:
                parent.user.set_password(password)

            parent.user.save()

        elif username and password:
            if User.objects.filter(username=username).exists():
                messages.error(request, "Bu username allaqachon mavjud.")
                return redirect("parent_update", pk=parent.pk)

            parent.user = User.objects.create_user(
                username=username,
                password=password,
                role="parent",
            )

        parent.save()
        parent.students.set(selected_students)

        messages.success(request, "Ota-ona ma’lumotlari yangilandi.")
        return redirect("parent_detail", pk=parent.pk)

    return render(request, "parents/form.html", {
        "parent": parent,
        "students": students,
        "title": "Ota-onani tahrirlash",
    })


@login_required
def parent_delete(request, pk):
    parent = get_object_or_404(Parent, pk=pk)

    if request.method == "POST":
        if parent.user:
            parent.user.delete()

        parent.delete()
        messages.success(request, "Ota-ona o‘chirildi.")
        return redirect("parent_list")

    return render(request, "parents/delete.html", {
        "parent": parent
    })


@login_required
def parent_children(request):
    parent = Parent.objects.filter(user=request.user).first()
    children_data = []

    if parent:
        children = parent.students.select_related("school_class").all()

        for child in children:
            results = StudentResult.objects.filter(
                student=child
            ).select_related("exam", "exam__subject")

            attendances = Attendance.objects.filter(
                student=child
            ).order_by("-date")[:10]

            children_data.append({
                "child": child,
                "results": results,
                "attendances": attendances,
            })

    return render(request, "parents/children.html", {
        "children_data": children_data
    })