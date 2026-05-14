from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from teachers.models import Teacher
from parents.models import Parent
from students.models import Student
from school_classes.models import SchoolClass
from .models import Subject, Exam, StudentResult


def can_manage_result(user, result):
    if user.role in ["admin", "director"]:
        return True

    if user.role == "teacher":
        teacher = Teacher.objects.filter(user=user).first()

        if not teacher:
            return False

        return (
            result.exam.subject in teacher.subjects.all()
            and result.student.school_class in teacher.classes.all()
        )

    return False


@login_required
def subject_create(request):
    if request.user.role not in ["admin", "director"]:
        messages.error(request, "Sizda fan qo‘shish huquqi yo‘q.")
        return redirect("subject_list")

    if request.method == "POST":
        Subject.objects.create(
            name=request.POST.get("name"),
            code=request.POST.get("code") or None,
            max_score=request.POST.get("max_score") or 100,
            default_question_score=request.POST.get("default_question_score") or 4,
            color=request.POST.get("color") or "#49ff9a",
            is_active=bool(request.POST.get("is_active")),
        )
        return redirect("subject_list")

    return render(request, "scores/subject_form.html", {
        "subject": None,
        "title": "Fan qo‘shish",
    })


@login_required
def subject_update(request, pk):
    if request.user.role not in ["admin", "director"]:
        messages.error(request, "Sizda fanni tahrirlash huquqi yo‘q.")
        return redirect("subject_list")

    subject = get_object_or_404(Subject, pk=pk)

    if request.method == "POST":
        subject.name = request.POST.get("name")
        subject.code = request.POST.get("code") or None
        subject.max_score = request.POST.get("max_score") or 100
        subject.default_question_score = request.POST.get("default_question_score") or 4
        subject.color = request.POST.get("color") or "#49ff9a"
        subject.is_active = bool(request.POST.get("is_active"))
        subject.save()
        return redirect("subject_list")

    return render(request, "scores/subject_form.html", {
        "subject": subject,
        "title": "Fanni tahrirlash",
    })


@login_required
def subject_delete(request, pk):
    if request.user.role not in ["admin", "director"]:
        messages.error(request, "Sizda fanni o‘chirish huquqi yo‘q.")
        return redirect("subject_list")

    subject = get_object_or_404(Subject, pk=pk)

    if request.method == "POST":
        subject.delete()
        return redirect("subject_list")

    return render(request, "scores/subject_delete.html", {
        "subject": subject,
    })


@login_required
def subject_seed(request):
    if request.user.role not in ["admin", "director"]:
        messages.error(request, "Sizda fan yaratish huquqi yo‘q.")
        return redirect("subject_list")

    default_subjects = [
        ("Matematika", "MATH", 100, 4, "#49ff9a"),
        ("Ingliz tili", "ENG", 100, 4, "#49ff9a"),
        ("Tarbiya", "TAR", 100, 4, "#49ff9a"),
        ("Kitobxonlik", "KIT", 100, 4, "#49ff9a"),
    ]

    for name, code, max_score, default_question_score, color in default_subjects:
        Subject.objects.get_or_create(
            name=name,
            defaults={
                "code": code,
                "max_score": max_score,
                "default_question_score": default_question_score,
                "color": color,
                "is_active": True,
            }
        )

    return redirect("subject_list")


@login_required
def subject_list(request):
    if request.user.role == "teacher":
        teacher = Teacher.objects.filter(user=request.user).first()
        subjects = teacher.subjects.all() if teacher else Subject.objects.none()
    elif request.user.role == "parent":
        parent = Parent.objects.filter(user=request.user).first()
        if parent:
            subjects = Subject.objects.filter(
                exams__results__student__in=parent.students.all()
            ).distinct()
        else:
            subjects = Subject.objects.none()
    else:
        subjects = Subject.objects.all()

    return render(request, "scores/subject_list.html", {
        "subjects": subjects
    })


@login_required
def score_list(request):
    query = request.GET.get("q", "")
    selected_subject = request.GET.get("subject", "")
    selected_month = request.GET.get("month", "")
    selected_year = request.GET.get("year", "")
    selected_class = request.GET.get("class", "")

    if request.user.role == "teacher":
        teacher = Teacher.objects.filter(user=request.user).first()

        if teacher:
            results = StudentResult.objects.select_related(
                "student", "student__school_class", "exam", "exam__subject"
            ).filter(
                exam__subject__in=teacher.subjects.all(),
                student__school_class__in=teacher.classes.all()
            ).distinct()

            students = Student.objects.filter(
                school_class__in=teacher.classes.all()
            ).select_related("school_class")

            classes = teacher.classes.all()
            subjects = teacher.subjects.all()
        else:
            results = StudentResult.objects.none()
            students = Student.objects.none()
            classes = SchoolClass.objects.none()
            subjects = Subject.objects.none()

    elif request.user.role == "parent":
        parent = Parent.objects.filter(user=request.user).first()

        if parent:
            results = StudentResult.objects.select_related(
                "student", "student__school_class", "exam", "exam__subject"
            ).filter(
                student__in=parent.students.all()
            )

            students = parent.students.select_related("school_class").all()

            classes = SchoolClass.objects.filter(
                students__in=parent.students.all()
            ).distinct()

            subjects = Subject.objects.filter(
                exams__results__student__in=parent.students.all()
            ).distinct()
        else:
            results = StudentResult.objects.none()
            students = Student.objects.none()
            classes = SchoolClass.objects.none()
            subjects = Subject.objects.none()

    else:
        results = StudentResult.objects.select_related(
            "student", "student__school_class", "exam", "exam__subject"
        ).all()

        students = Student.objects.select_related("school_class").all()
        classes = SchoolClass.objects.all()
        subjects = Subject.objects.all()

    if query:
        results = results.filter(
            Q(student__first_name__icontains=query)
            | Q(student__last_name__icontains=query)
            | Q(student__school_class__name__icontains=query)
            | Q(exam__subject__name__icontains=query)
        )

    if selected_subject:
        results = results.filter(exam__subject_id=selected_subject)

    if selected_month:
        results = results.filter(exam__month=selected_month)

    if selected_year:
        results = results.filter(exam__year=selected_year)

    if selected_class:
        results = results.filter(student__school_class_id=selected_class)

    total_results = results.count()
    percentages = [item.percentage for item in results]

    average_percentage = round(sum(percentages) / len(percentages), 1) if percentages else 0
    highest_percentage = round(max(percentages), 1) if percentages else 0
    lowest_percentage = round(min(percentages), 1) if percentages else 0

    results = results.order_by("-exam__year", "-exam__month", "student__last_name")

    paginator = Paginator(results, 30)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "scores/score_list.html", {
        "scores": page_obj,
        "page_obj": page_obj,

        "students": students,
        "subjects": subjects,
        "classes": classes,
        "months": Exam.Month.choices,

        "query": query,
        "selected_subject": selected_subject,
        "selected_month": selected_month,
        "selected_year": selected_year,
        "selected_class": selected_class,

        "total_results": total_results,
        "average_percentage": average_percentage,
        "highest_percentage": highest_percentage,
        "lowest_percentage": lowest_percentage,
    })


@login_required
def score_create(request):
    if request.user.role == "parent":
        messages.error(request, "Ota-ona natija qo‘sha olmaydi.")
        return redirect("score_list")

    if request.user.role == "teacher":
        teacher = Teacher.objects.filter(user=request.user).first()

        if teacher:
            students = Student.objects.filter(
                school_class__in=teacher.classes.all()
            ).select_related("school_class")

            subjects = teacher.subjects.all()
        else:
            students = Student.objects.none()
            subjects = Subject.objects.none()
    else:
        students = Student.objects.select_related("school_class").all()
        subjects = Subject.objects.all()

    if request.method == "POST":
        student_id = request.POST.get("student")
        subject_id = request.POST.get("subject")

        student = get_object_or_404(Student, id=student_id)
        subject = get_object_or_404(Subject, id=subject_id)

        if request.user.role == "teacher":
            teacher = Teacher.objects.filter(user=request.user).first()

            if (
                not teacher
                or student.school_class not in teacher.classes.all()
                or subject not in teacher.subjects.all()
            ):
                messages.error(request, "Siz bu o‘quvchiga bu fan bo‘yicha natija qo‘sha olmaysiz.")
                return redirect("score_list")

        title = request.POST.get("title")
        month = request.POST.get("month")
        year = request.POST.get("year") or 2026
        total_questions = request.POST.get("total_questions") or 25
        score_per_question = request.POST.get("score_per_question") or 4
        correct_answers = request.POST.get("correct_answers") or 0
        comment = request.POST.get("comment")

        exam, created = Exam.objects.get_or_create(
            title=title,
            subject=subject,
            month=month,
            year=year,
            defaults={
                "total_questions": total_questions,
                "score_per_question": score_per_question,
            }
        )

        if not created:
            exam.total_questions = total_questions
            exam.score_per_question = score_per_question
            exam.save()

        StudentResult.objects.update_or_create(
            exam=exam,
            student=student,
            defaults={
                "correct_answers": correct_answers,
                "comment": comment,
            }
        )

        messages.success(request, "Natija saqlandi.")
        return redirect("score_list")

    return render(request, "scores/score_form.html", {
        "students": students,
        "subjects": subjects,
        "months": Exam.Month.choices,
        "title": "Natija qo‘shish",
    })


@login_required
def score_update(request, pk):
    result = get_object_or_404(
        StudentResult.objects.select_related(
            "student",
            "student__school_class",
            "exam",
            "exam__subject"
        ),
        pk=pk
    )

    if not can_manage_result(request.user, result):
        messages.error(request, "Sizda bu natijani tahrirlash huquqi yo‘q.")
        return redirect("score_list")

    if request.user.role == "teacher":
        teacher = Teacher.objects.filter(user=request.user).first()
        students = Student.objects.filter(
            school_class__in=teacher.classes.all()
        ).select_related("school_class") if teacher else Student.objects.none()
        subjects = teacher.subjects.all() if teacher else Subject.objects.none()
    else:
        students = Student.objects.select_related("school_class").all()
        subjects = Subject.objects.all()

    if request.method == "POST":
        student_id = request.POST.get("student")
        subject_id = request.POST.get("subject")

        student = get_object_or_404(Student, id=student_id)
        subject = get_object_or_404(Subject, id=subject_id)

        if request.user.role == "teacher":
            teacher = Teacher.objects.filter(user=request.user).first()

            if (
                not teacher
                or student.school_class not in teacher.classes.all()
                or subject not in teacher.subjects.all()
            ):
                messages.error(request, "Siz bu o‘quvchi/fan natijasini tahrirlay olmaysiz.")
                return redirect("score_list")

        result.exam.title = request.POST.get("title")
        result.exam.subject = subject
        result.exam.month = request.POST.get("month")
        result.exam.year = request.POST.get("year") or 2026
        result.exam.total_questions = request.POST.get("total_questions") or 25
        result.exam.score_per_question = request.POST.get("score_per_question") or 4
        result.exam.save()

        result.student = student
        result.correct_answers = request.POST.get("correct_answers") or 0
        result.comment = request.POST.get("comment")
        result.save()

        messages.success(request, "Natija yangilandi.")
        return redirect("score_list")

    return render(request, "scores/score_form.html", {
        "students": students,
        "subjects": subjects,
        "months": Exam.Month.choices,
        "title": "Natijani tahrirlash",
        "result": result,
    })


@login_required
def score_delete(request, pk):
    result = get_object_or_404(
        StudentResult.objects.select_related(
            "student",
            "student__school_class",
            "exam",
            "exam__subject"
        ),
        pk=pk
    )

    if not can_manage_result(request.user, result):
        messages.error(request, "Sizda bu natijani o‘chirish huquqi yo‘q.")
        return redirect("score_list")

    if request.method == "POST":
        result.delete()
        messages.success(request, "Natija o‘chirildi.")
        return redirect("score_list")

    return render(request, "scores/score_delete.html", {
        "score_obj": result
    })


@login_required
def rating_list(request):
    if request.user.role == "parent":
        parent = Parent.objects.filter(user=request.user).first()
        students = parent.students.select_related("school_class").all() if parent else Student.objects.none()

    elif request.user.role == "teacher":
        teacher = Teacher.objects.filter(user=request.user).first()
        students = Student.objects.filter(
            school_class__in=teacher.classes.all()
        ).select_related("school_class") if teacher else Student.objects.none()

    else:
        students = Student.objects.select_related("school_class").all()

    rating_data = []

    for student in students:
        results = StudentResult.objects.filter(student=student)

        if results.exists():
            total_percentage = 0

            for result in results:
                total_percentage += result.percentage

            average = total_percentage / results.count()

            rating_data.append({
                "student": student,
                "average": round(average, 1),
                "results_count": results.count(),
            })

    rating_data.sort(key=lambda item: item["average"], reverse=True)

    return render(request, "scores/rating_list.html", {
        "ratings": rating_data
    })