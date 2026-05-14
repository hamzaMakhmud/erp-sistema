from django.urls import path

from .views import (
    subject_list,
    subject_seed,
    subject_create,
    subject_update,
    subject_delete,

    score_list,
    score_create,
    score_update,
    score_delete,

    rating_list,
)

urlpatterns = [
    path("subjects/", subject_list, name="subject_list"),
    path("subjects/seed/", subject_seed, name="subject_seed"),
    path("subjects/create/", subject_create, name="subject_create"),
    path("subjects/<int:pk>/edit/", subject_update, name="subject_update"),
    path("subjects/<int:pk>/delete/", subject_delete, name="subject_delete"),

    path("ratings/", rating_list, name="rating_list"),

    path("", score_list, name="score_list"),
    path("create/", score_create, name="score_create"),
    path("<int:pk>/edit/", score_update, name="score_update"),
    path("<int:pk>/delete/", score_delete, name="score_delete"),
]