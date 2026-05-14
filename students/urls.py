from django.urls import path
from .views import (
    student_list,
    student_create,
    student_detail,
    student_update,
    student_delete,
    student_import_excel,
)

urlpatterns = [
    path("", student_list, name="student_list"),
    path("create/", student_create, name="student_create"),
    path("import/", student_import_excel, name="student_import_excel"),
    path("<int:pk>/", student_detail, name="student_detail"),
    path("<int:pk>/edit/", student_update, name="student_update"),
    path("<int:pk>/delete/", student_delete, name="student_delete"),
]