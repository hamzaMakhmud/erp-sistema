from django.db import models
from django.utils.translation import gettext_lazy as _
from students.models import Student


class StudentDiscount(models.Model):
    """
    Oquvchilar uchun chegirma tizimi
    Har bir oquvchi uchun alohida chegirma berish imkoniyati
    """
    class DiscountType(models.TextChoices):
        PERCENTAGE = "percentage", "Foiz (%)"
        FIXED_AMOUNT = "fixed", "Belgilangan miqdor (so'm)"
        FREE = "free", "Tekin"

    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE,
        related_name="discount",
        verbose_name="Oquvchi"
    )
    
    discount_type = models.CharField(
        max_length=20,
        choices=DiscountType.choices,
        default=DiscountType.PERCENTAGE,
        verbose_name="Chegirma turi"
    )
    
    discount_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Chegirma miqdori",
        help_text="Foiz uchun (0-100), yoki so'm miqdori"
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name="Faol"
    )
    
    start_date = models.DateField(
        verbose_name="Boshlanish sanasi",
        auto_now_add=True
    )
    
    end_date = models.DateField(
        blank=True,
        null=True,
        verbose_name="Tugash sanasi"
    )
    
    reason = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Sababi",
        help_text="Chegirma sababini kiriting (masalan: faqirlik, sportchi, ijodiy talenta)"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Oquvchi chegirmasi"
        verbose_name_plural = "Oquvchilar chegirmasi"
        ordering = ["-created_at"]

    def __str__(self):
        if self.discount_type == self.DiscountType.FREE:
            return f"{self.student} - Tekin"
        elif self.discount_type == self.DiscountType.PERCENTAGE:
            return f"{self.student} - {self.discount_value}%"
        else:
            return f"{self.student} - {self.discount_value} so'm"

    def get_discount_description(self):
        """Chegirmaning to'liq tavsifi"""
        if self.discount_type == self.DiscountType.FREE:
            return "Tekin ta'lim"
        elif self.discount_type == self.DiscountType.PERCENTAGE:
            return f"Foiz chegirmasi: {self.discount_value}%"
        else:
            return f"Belgilangan chegirma: {self.discount_value} so'm"


class Payment(models.Model):
    """
    To'lov tizimi - har bir oquvchining to'lovlarini kuzatadi
    """
    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "Kutilmoqda"
        PAID = "paid", "To'langan"
        PARTIALLY_PAID = "partially_paid", "Qisman to'langan"
        OVERDUE = "overdue", "Muddati o'tgan"
        CANCELLED = "cancelled", "Bekor qilindi"

    class PaymentMethod(models.TextChoices):
        CASH = "cash", "Naqd"
        CARD = "card", "Karta"
        TRANSFER = "transfer", "O'tkazma"
        PAYME = "payme", "Payme"
        CLICK = "click", "Click"
        APELSIN = "apelsin", "Apelsin"

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="payments",
        verbose_name="Oquvchi"
    )

    month = models.CharField(
        max_length=20,
        verbose_name="Oy"
    )

    year = models.IntegerField(
        verbose_name="Yil"
    )

    base_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="Asl miqdori",
        help_text="Chegirmadan oldin miqdori"
    )

    discount_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0,
        verbose_name="Chegirma miqdori"
    )

    payable_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="To'lash kerak bo'lgan miqdori"
    )

    paid_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0,
        verbose_name="To'langan miqdori"
    )

    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        verbose_name="Holati"
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        blank=True,
        verbose_name="To'lov usuli"
    )

    payment_date = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name="To'lov sanasi"
    )

    reference_number = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Ish havolasi",
        help_text="To'lov havolasi yoki chek raqami"
    )

    notes = models.TextField(
        blank=True,
        verbose_name="Izohlar"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "To'lov"
        verbose_name_plural = "To'lovlar"
        ordering = ["-year", "-month", "student"]
        unique_together = ["student", "month", "year"]

    def __str__(self):
        return f"{self.student} - {self.month}/{self.year} ({self.get_status_display()})"

    def get_remaining_amount(self):
        """To'lash kerak bo'lgan qolgan miqdor"""
        return self.payable_amount - self.paid_amount

    def calculate_discount(self):
        """Chegirmani hisoblash"""
        try:
            discount = self.student.discount
            if discount.discount_type == StudentDiscount.DiscountType.FREE:
                return self.base_amount
            elif discount.discount_type == StudentDiscount.DiscountType.PERCENTAGE:
                return (self.base_amount * discount.discount_value) / 100
            elif discount.discount_type == StudentDiscount.DiscountType.FIXED_AMOUNT:
                return discount.discount_value
        except StudentDiscount.DoesNotExist:
            return 0
        return 0


class PaymentPlan(models.Model):
    """
    Oquvchi uchun oylik to'lov rejasi
    """
    class PlanStatus(models.TextChoices):
        ACTIVE = "active", "Faol"
        COMPLETED = "completed", "Tugatildi"
        SUSPENDED = "suspended", "To'xtatildi"

    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE,
        related_name="payment_plan",
        verbose_name="Oquvchi"
    )

    total_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="Jami miqdori"
    )

    number_of_months = models.IntegerField(
        default=12,
        verbose_name="Oylar soni"
    )

    monthly_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="Oylik to'lov"
    )

    start_date = models.DateField(
        verbose_name="Boshlanish sanasi"
    )

    end_date = models.DateField(
        verbose_name="Tugash sanasi"
    )

    status = models.CharField(
        max_length=20,
        choices=PlanStatus.choices,
        default=PlanStatus.ACTIVE,
        verbose_name="Rejaning holati"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "To'lov rejasi"
        verbose_name_plural = "To'lov rejalaari"
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.student} - {self.number_of_months} oy ({self.monthly_amount} so'm)"

    def get_total_paid(self):
        """Jami to'langan miqdor"""
        from django.db.models import Sum
        total = self.student.payments.filter(
            status__in=[Payment.PaymentStatus.PAID, Payment.PaymentStatus.PARTIALLY_PAID]
        ).aggregate(total=Sum('paid_amount'))['total']
        return total or 0

    def get_remaining_amount(self):
        """Jami qolgan miqdor"""
        return self.total_amount - self.get_total_paid()


class PaymentHistory(models.Model):
    """
    To'lovlar tarixini vaqt ichida kuzatish
    """
    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name="history_records",
        verbose_name="To'lov"
    )

    amount_paid = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        verbose_name="To'langan miqdori"
    )

    payment_method = models.CharField(
        max_length=20,
        choices=Payment.PaymentMethod.choices,
        verbose_name="To'lov usuli"
    )

    payment_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name="To'lov sanasi"
    )

    reference_number = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Ish havolasi"
    )

    notes = models.TextField(
        blank=True,
        verbose_name="Izohlar"
    )

    created_by = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Tomonidan kiritilgan"
    )

    class Meta:
        verbose_name = "To'lov tarixi"
        verbose_name_plural = "To'lovlar tarixi"
        ordering = ["-payment_date"]

    def __str__(self):
        return f"{self.payment.student} - {self.amount_paid} so'm ({self.payment_date.strftime('%d.%m.%Y')})"
