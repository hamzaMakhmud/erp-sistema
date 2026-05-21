from django.urls import path
from . import views

urlpatterns = [
    path("", views.PaymentListView.as_view(), name="payment-list"),
    path("create/", views.PaymentCreateView.as_view(), name="payment-create"),
    path("dashboard/", views.PaymentDashboardView.as_view(), name="payment-dashboard"),
    path("quick-payment/", views.QuickPaymentView.as_view(), name="quick-payment"),

    path("<int:pk>/", views.PaymentDetailView.as_view(), name="payment-detail"),
    path("<int:pk>/edit/", views.PaymentUpdateView.as_view(), name="payment-update"),
    path("<int:pk>/delete/", views.PaymentDeleteView.as_view(), name="payment-delete"),

    path("discounts/", views.StudentDiscountListView.as_view(), name="discount-list"),
    path("discounts/create/", views.StudentDiscountCreateView.as_view(), name="discount-create"),
    path("discounts/<int:pk>/edit/", views.StudentDiscountUpdateView.as_view(), name="discount-update"),
    path("discounts/<int:pk>/delete/", views.StudentDiscountDeleteView.as_view(), name="discount-delete"),

    path("student/<int:student_id>/payments/", views.StudentPaymentDetailView.as_view(), name="student-payments"),
]