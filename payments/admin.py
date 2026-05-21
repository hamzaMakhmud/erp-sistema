from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum
from .models import StudentDiscount, Payment, PaymentPlan, PaymentHistory


@admin.register(StudentDiscount)
class StudentDiscountAdmin(admin.ModelAdmin):
    list_display = [
        'student',
        'get_discount_display',
        'get_status_badge',
        'reason',
        'start_date'
    ]
    list_filter = ['discount_type', 'is_active', 'start_date']
    search_fields = ['student__first_name', 'student__last_name', 'reason']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Oquvchi Ma\'lumotlari', {
            'fields': ('student',)
        }),
        ('Chegirma Parametrlari', {
            'fields': ('discount_type', 'discount_value', 'reason')
        }),
        ('Vaqt Oraligi', {
            'fields': ('start_date', 'end_date')
        }),
        ('Holati', {
            'fields': ('is_active',)
        }),
        ('Tizim Ma\'lumotlari', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_discount_display(self, obj):
        """Chegirmani formatlangan ko'rinishda ko'rsatish"""
        if obj.discount_type == StudentDiscount.DiscountType.FREE:
            return format_html(
                '<span style="background-color: #90EE90; padding: 5px 10px; border-radius: 3px;">Tekin</span>'
            )
        elif obj.discount_type == StudentDiscount.DiscountType.PERCENTAGE:
            return f"{obj.discount_value}%"
        else:
            return f"{obj.discount_value} so'm"
    
    get_discount_display.short_description = "Chegirma"

    def get_status_badge(self, obj):
        """Holat badge"""
        if obj.is_active:
            color = 'green'
            status = 'Faol'
        else:
            color = 'red'
            status = 'Faol emas'
        return format_html(
            f'<span style="background-color: {color}; color: white; padding: 5px 10px; border-radius: 3px;">{status}</span>'
        )
    
    get_status_badge.short_description = "Holati"


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'get_student_name',
        'get_period',
        'payable_amount',
        'paid_amount',
        'get_remaining',
        'get_status_badge',
        'payment_date'
    ]
    list_filter = ['status', 'payment_method', 'year', 'created_at']
    search_fields = ['student__first_name', 'student__last_name', 'reference_number']
    readonly_fields = ['created_at', 'updated_at', 'discount_amount', 'payable_amount']
    date_hierarchy = 'payment_date'
    
    fieldsets = (
        ('Oquvchi Ma\'lumotlari', {
            'fields': ('student',)
        }),
        ('To\'lov Davri', {
            'fields': ('month', 'year')
        }),
        ('Miqdor Ma\'lumotlari', {
            'fields': ('base_amount', 'discount_amount', 'payable_amount', 'paid_amount')
        }),
        ('To\'lov Ma\'lumotlari', {
            'fields': ('status', 'payment_method', 'payment_date', 'reference_number')
        }),
        ('Izohlar', {
            'fields': ('notes',)
        }),
        ('Tizim Ma\'lumotlari', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_student_name(self, obj):
        return f"{obj.student.last_name} {obj.student.first_name}"
    
    get_student_name.short_description = "Oquvchi"

    def get_period(self, obj):
        return f"{obj.month}/{obj.year}"
    
    get_period.short_description = "Davr"

    def get_remaining(self, obj):
        remaining = obj.get_remaining_amount()
        if remaining == 0:
            color = 'green'
        elif remaining < 0:
            color = 'orange'
        else:
            color = 'red'
        return format_html(
            f'<span style="color: {color};">{remaining} so\'m</span>'
        )
    
    get_remaining.short_description = "Qolgan"

    def get_status_badge(self, obj):
        """Holat badge"""
        colors = {
            'pending': '#FFA500',
            'paid': '#90EE90',
            'partially_paid': '#FFD700',
            'overdue': '#FF6347',
            'cancelled': '#D3D3D3'
        }
        color = colors.get(obj.status, '#808080')
        return format_html(
            f'<span style="background-color: {color}; color: white; padding: 5px 10px; border-radius: 3px;">{obj.get_status_display()}</span>'
        )
    
    get_status_badge.short_description = "Holati"


@admin.register(PaymentPlan)
class PaymentPlanAdmin(admin.ModelAdmin):
    list_display = [
        'student',
        'monthly_amount',
        'number_of_months',
        'total_amount',
        'get_total_paid',
        'get_status_badge',
        'start_date'
    ]
    list_filter = ['status', 'start_date', 'end_date']
    search_fields = ['student__first_name', 'student__last_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Oquvchi Ma\'lumotlari', {
            'fields': ('student',)
        }),
        ('To\'lov Rejasi', {
            'fields': ('total_amount', 'number_of_months', 'monthly_amount')
        }),
        ('Vaqt Oraligi', {
            'fields': ('start_date', 'end_date')
        }),
        ('Holati', {
            'fields': ('status',)
        }),
        ('Tizim Ma\'lumotlari', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_total_paid(self, obj):
        total_paid = obj.get_total_paid()
        return format_html(f'<b>{total_paid} so\'m</b>')
    
    get_total_paid.short_description = "Jami To'langan"

    def get_status_badge(self, obj):
        colors = {
            'active': '#90EE90',
            'completed': '#4169E1',
            'suspended': '#FFA500'
        }
        color = colors.get(obj.status, '#808080')
        return format_html(
            f'<span style="background-color: {color}; color: white; padding: 5px 10px; border-radius: 3px;">{obj.get_status_display()}</span>'
        )
    
    get_status_badge.short_description = "Holati"


@admin.register(PaymentHistory)
class PaymentHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'get_student_name',
        'amount_paid',
        'payment_method',
        'payment_date',
        'reference_number'
    ]
    list_filter = ['payment_method', 'payment_date']
    search_fields = ['payment__student__first_name', 'payment__student__last_name', 'reference_number']
    readonly_fields = ['payment_date']
    
    fieldsets = (
        ('To\'lov Ma\'lumotlari', {
            'fields': ('payment', 'amount_paid', 'payment_method')
        }),
        ('Sanalar', {
            'fields': ('payment_date',)
        }),
        ('Ish Havolasi va Izohlar', {
            'fields': ('reference_number', 'notes')
        }),
        ('Foydalanuvchi', {
            'fields': ('created_by',)
        }),
    )

    def get_student_name(self, obj):
        return f"{obj.payment.student.last_name} {obj.payment.student.first_name}"
    
    get_student_name.short_description = "Oquvchi"

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user.username if request.user else "Sistema"
        super().save_model(request, obj, form, change)
