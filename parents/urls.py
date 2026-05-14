from django.urls import path

from .views import (
    parent_list,
    parent_create,
    parent_detail,
    parent_update,
    parent_delete,
    parent_children,
)

urlpatterns = [
    path("", parent_list, name="parent_list"),
    path("children/", parent_children, name="parent_children"),
    path("create/", parent_create, name="parent_create"),
    path("<int:pk>/", parent_detail, name="parent_detail"),
    path("<int:pk>/edit/", parent_update, name="parent_update"),
    path("<int:pk>/delete/", parent_delete, name="parent_delete"),
]
