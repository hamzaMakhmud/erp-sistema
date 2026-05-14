from django.urls import path
from .views import (
    class_list,
    class_create,
    class_update,
    class_delete,
    class_import_excel,
)

urlpatterns = [
    path("", class_list, name="class_list"),
    path("create/", class_create, name="class_create"),
    path("<int:pk>/edit/", class_update, name="class_update"),
    path("<int:pk>/delete/", class_delete, name="class_delete"),
    path("import/", class_import_excel, name="class_import_excel"),
]