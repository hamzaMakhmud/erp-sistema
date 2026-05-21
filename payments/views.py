from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.db.models import Sum, Q
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Payment, StudentDiscount, PaymentPlan, PaymentHistory
from students.models import Student


class PaymentListView(LoginRequiredMixin, ListView):
    """Barcha to'lovlarni ko'rsatish"""
    model = Payment
    template_name = 'payments/payment_list.html'
    context_object_name = 'payments'
    paginate_by = 20

    def get_queryset(self):
        queryset = Payment.objects.select_related('student')
        
        # Filter bo'yicha izlash
        status = self.request.GET.get('status')
        student = self.request.GET.get('student')
        month = self.request.GET.get('month')
        year = self.request.GET.get('year')
        
        if status:
            queryset = queryset.filter(status=status)
        if student:
            queryset = queryset.filter(
                Q(student__first_name__icontains=student) |
                Q(student__last_name__icontains=student)
            )
        if month:
            queryset = queryset.filter(month=month)
        if year:
            queryset = queryset.filter(year=year)
        
        return queryset.order_by('-year', '-month')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Statistika
        total_amount = Payment.objects.aggregate(Sum('payable_amount'))['payable_amount__sum'] or 0
        total_paid = Payment.objects.aggregate(Sum('paid_amount'))['paid_amount__sum'] or 0
        
        context.update({
            'total_amount': total_amount,
            'total_paid': total_paid,
            'total_remaining': total_amount - total_paid,
            'status_choices': Payment.PaymentStatus.choices,
        })
        
        return context


class PaymentDetailView(LoginRequiredMixin, DetailView):
    """To'lov detallarini ko'rsatish"""
    model = Payment
    template_name = 'payments/payment_detail.html'
    context_object_name = 'payment'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['history'] = self.object.history_records.all()
        return context


class PaymentCreateView(LoginRequiredMixin, CreateView):
    """Yangi to'lov yaratish"""
    model = Payment
    template_name = 'payments/payment_form.html'
    fields = ['student', 'month', 'year', 'base_amount', 'status', 'payment_method', 'payment_date', 'notes']
    success_url = reverse_lazy('payment_list')

    def form_valid(self, form):
        payment = form.save(commit=False)
        
        # Chegirmani hisoblash
        discount_amount = payment.calculate_discount()
        payment.discount_amount = discount_amount
        payment.payable_amount = payment.base_amount - discount_amount
        
        response = super().form_valid(form)
        
        # Agar to'lov holatı "To'langan" bo'lsa, to'lov tarixiga qo'shish
        if payment.status == Payment.PaymentStatus.PAID:
            payment.paid_amount = payment.payable_amount
            payment.payment_date = timezone.now()
            payment.save()
            
            PaymentHistory.objects.create(
                payment=payment,
                amount_paid=payment.payable_amount,
                payment_method=payment.payment_method,
                reference_number=payment.reference_number,
                notes=payment.notes,
                created_by=self.request.user.username
            )
        
        return response


class PaymentUpdateView(LoginRequiredMixin, UpdateView):
    """To'lovni tahrirlash"""
    model = Payment
    template_name = 'payments/payment_form.html'
    fields = ['student', 'month', 'year', 'base_amount', 'status', 'payment_method', 'payment_date', 'reference_number', 'notes']
    success_url = reverse_lazy('payment_list')

    def form_valid(self, form):
        payment = form.save(commit=False)
        
        # Chegirmani qayta hisoblash
        discount_amount = payment.calculate_discount()
        payment.discount_amount = discount_amount
        payment.payable_amount = payment.base_amount - discount_amount
        
        # Agar paid_amount > payable_amount bo'lsa, uni to'g'rilash
        if payment.paid_amount > payment.payable_amount:
            payment.paid_amount = payment.payable_amount
        
        return super().form_valid(form)


class PaymentDeleteView(LoginRequiredMixin, DeleteView):
    """To'lovni o'chirish"""
    model = Payment
    template_name = 'payments/payment_confirm_delete.html'
    success_url = reverse_lazy('payment_list')


class StudentDiscountListView(LoginRequiredMixin, ListView):
    """Barcha chegirmalarni ko'rsatish"""
    model = StudentDiscount
    template_name = 'payments/discount_list.html'
    context_object_name = 'discounts'
    paginate_by = 20

    def get_queryset(self):
        queryset = StudentDiscount.objects.select_related('student')
        
        status = self.request.GET.get('status')
        discount_type = self.request.GET.get('type')
        student = self.request.GET.get('student')
        
        if status:
            queryset = queryset.filter(is_active=status == 'active')
        if discount_type:
            queryset = queryset.filter(discount_type=discount_type)
        if student:
            queryset = queryset.filter(
                Q(student__first_name__icontains=student) |
                Q(student__last_name__icontains=student)
            )
        
        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['discount_types'] = StudentDiscount.DiscountType.choices
        return context


class StudentDiscountCreateView(LoginRequiredMixin, CreateView):
    """Oquvchi uchun chegirma yaratish"""
    model = StudentDiscount
    template_name = 'payments/discount_form.html'
    fields = ['student', 'discount_type', 'discount_value', 'end_date', 'reason', 'is_active']
    success_url = reverse_lazy('discount_list')


class StudentDiscountUpdateView(LoginRequiredMixin, UpdateView):
    """Chegirmani tahrirlash"""
    model = StudentDiscount
    template_name = 'payments/discount_form.html'
    fields = ['discount_type', 'discount_value', 'end_date', 'reason', 'is_active']
    success_url = reverse_lazy('discount_list')


class StudentDiscountDeleteView(LoginRequiredMixin, DeleteView):
    """Chegirmani o'chirish"""
    model = StudentDiscount
    template_name = 'payments/discount_confirm_delete.html'
    success_url = reverse_lazy('discount_list')


class StudentPaymentDetailView(LoginRequiredMixin, DetailView):
    """Oquvchining barcha to'lovlarini ko'rsatish"""
    model = Student
    template_name = 'payments/student_payment_detail.html'
    context_object_name = 'student'
    pk_url_kwarg = 'student_id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        student = self.object
        
        # Oquvchining barcha to'lovlari
        payments = student.payments.all().order_by('-year', '-month')
        
        # Statistika
        total_payable = payments.aggregate(Sum('payable_amount'))['payable_amount__sum'] or 0
        total_paid = payments.aggregate(Sum('paid_amount'))['paid_amount__sum'] or 0
        
        # Chegirma ma'lumotlari
        try:
            discount = student.discount
        except StudentDiscount.DoesNotExist:
            discount = None
        
        # To'lov rejasi
        try:
            payment_plan = student.payment_plan
        except PaymentPlan.DoesNotExist:
            payment_plan = None
        
        context.update({
            'payments': payments,
            'discount': discount,
            'payment_plan': payment_plan,
            'total_payable': total_payable,
            'total_paid': total_paid,
            'total_remaining': total_payable - total_paid,
        })
        
        return context


class PaymentDashboardView(LoginRequiredMixin, View):
    """To'lovlar uchun dashboard"""
    template_name = 'payments/dashboard.html'

    def get(self, request):
        # Umumiy statistika
        total_payable = Payment.objects.aggregate(Sum('payable_amount'))['payable_amount__sum'] or 0
        total_paid = Payment.objects.aggregate(Sum('paid_amount'))['paid_amount__sum'] or 0
        total_remaining = total_payable - total_paid
        
        # Holat bo'yicha statistika
        paid_count = Payment.objects.filter(status=Payment.PaymentStatus.PAID).count()
        pending_count = Payment.objects.filter(status=Payment.PaymentStatus.PENDING).count()
        partially_paid_count = Payment.objects.filter(status=Payment.PaymentStatus.PARTIALLY_PAID).count()
        overdue_count = Payment.objects.filter(status=Payment.PaymentStatus.OVERDUE).count()
        
        # Chegirma bo'yicha statistika
        free_students = StudentDiscount.objects.filter(
            discount_type=StudentDiscount.DiscountType.FREE,
            is_active=True
        ).count()
        discounted_students = StudentDiscount.objects.filter(
            is_active=True
        ).count()
        
        # Oxirgi 10 ta to'lov
        recent_payments = Payment.objects.select_related('student').order_by('-payment_date')[:10]
        
        context = {
            'total_payable': total_payable,
            'total_paid': total_paid,
            'total_remaining': total_remaining,
            'paid_count': paid_count,
            'pending_count': pending_count,
            'partially_paid_count': partially_paid_count,
            'overdue_count': overdue_count,
            'free_students': free_students,
            'discounted_students': discounted_students,
            'recent_payments': recent_payments,
        }
        
        return render(request, self.template_name, context)


class QuickPaymentView(LoginRequiredMixin, View):
    """Tezkor to'lov qo'shish"""
    template_name = 'payments/quick_payment.html'

    def get(self, request):
        students = Student.objects.filter(status=Student.Status.ACTIVE)
        context = {'students': students}
        return render(request, self.template_name, context)

    def post(self, request):
        student_id = request.POST.get('student')
        amount_paid = request.POST.get('amount_paid')
        payment_method = request.POST.get('payment_method')
        reference_number = request.POST.get('reference_number', '')
        
        try:
            student = Student.objects.get(id=student_id)
            
            # Eng so'nggi to'lanmagan to'lovni topish
            pending_payment = Payment.objects.filter(
                student=student,
                status__in=[Payment.PaymentStatus.PENDING, Payment.PaymentStatus.PARTIALLY_PAID]
            ).first()
            
            if pending_payment:
                # Mavjud to'lovga miqdor qo'shish
                amount_paid = float(amount_paid)
                pending_payment.paid_amount += amount_paid
                
                if pending_payment.paid_amount >= pending_payment.payable_amount:
                    pending_payment.status = Payment.PaymentStatus.PAID
                else:
                    pending_payment.status = Payment.PaymentStatus.PARTIALLY_PAID
                
                pending_payment.payment_date = timezone.now()
                pending_payment.payment_method = payment_method
                pending_payment.save()
                
                # To'lov tarixiga qo'shish
                PaymentHistory.objects.create(
                    payment=pending_payment,
                    amount_paid=amount_paid,
                    payment_method=payment_method,
                    reference_number=reference_number,
                    created_by=request.user.username
                )
                
                return redirect('payment_detail', pk=pending_payment.id)
        except Exception as e:
            context = {'error': str(e), 'students': Student.objects.filter(status=Student.Status.ACTIVE)}
            return render(request, self.template_name, context)
        
        return redirect('quick_payment')
