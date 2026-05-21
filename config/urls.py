from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LoginView, LogoutView

urlpatterns = [
    path("admin/", admin.site.urls),

    path(
        "login/",
        LoginView.as_view(
            template_name="accounts/login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),

    path("logout/", LogoutView.as_view(), name="logout"),

    path("students/", include("students.urls")),
    path("teachers/", include("teachers.urls")),
    path("classes/", include("school_classes.urls")),
    path("scores/", include("scores.urls")),
    path("attendance/", include("attendance.urls")),
    path("parents/", include("parents.urls")),
    path("reports/", include("reports.urls")),
    path("payments/", include("payments.urls")),

    path("", include("dashboard.urls")),
]