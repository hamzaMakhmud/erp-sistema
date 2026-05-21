# 💳 Professional Payment System for Gimna School

## Tizimning Tavsifi (System Overview)

Ushbu to'lov tizimi maktab oquvchilariga individual chegirma berilganida, oylik to'lovlarni to'g'ri hisoblashi uchun professional tizimdir.

### Asosiy Xususiyatlar:

✅ **Alohida Chegirmalar** - Har bir oquvchi uchun individual chegirma berish
✅ **Flexible To'lov Usullari** - Naqd, karta, o'tkazma, Payme, Click, Apelsin
✅ **Tarix Kuzatish** - Har bir to'lovni to'liq tarix bilan saqlash
✅ **Avtomatik Hisoblash** - Chegirmalarni avtomatik tarzda hisoblab chiqish
✅ **Admin Interfeysi** - Django admin'dan to'liq boshqarish
✅ **Dashboard** - Statistika va tahlillar

---

## 📊 Tizimning Tuzilishi

### Models (Ma'lumot Bazasi Jadvallari)

#### 1. **StudentDiscount** - Oquvchi Chegirmasi
```
- student: Oquvchiga bog'lanish (OneToOne)
- discount_type: Chegirma turi (Foiz, Belgilangan miqdor, Tekin)
- discount_value: Chegirma miqdori
- is_active: Chegirmani faol/faol emasligi
- start_date: Boshlanish sanasi
- end_date: Tugash sanasi (ixtiyoriy)
- reason: Chegirma sababi
```

**Chegirma Turlari:**
- `percentage`: Foiz chegirmasi (0-100%)
- `fixed`: Belgilangan miqdor (so'm)
- `free`: Tekin ta'lim (hammasini bekor qilish)

#### 2. **Payment** - To'lov
```
- student: Oquvchiga bog'lanish (ForeignKey)
- month: Oy (masalan: "Yanvar", "Fevral")
- year: Yil (2024, 2025)
- base_amount: Asl miqdor (chegirmadan oldin)
- discount_amount: Chegirma miqdori (avtomatik hisoblangan)
- payable_amount: To'lash kerak bo'lgan miqdori
- paid_amount: To'langan miqdori
- status: Holati (Kutilmoqda, To'langan, Qisman to'langan, Muddati o'tgan)
- payment_method: To'lov usuli
- payment_date: To'lov sanasi
- reference_number: Chek/transaksiya raqami
```

#### 3. **PaymentPlan** - To'lov Rejasi
```
- student: Oquvchiga bog'lanish (OneToOne)
- total_amount: Jami miqdor
- number_of_months: Oylar soni
- monthly_amount: Oylik to'lov miqdori
- start_date: Rejaning boshlanish sanasi
- end_date: Rejaning tugash sanasi
- status: Rejaning holati (Faol, Tugatildi, To'xtatildi)
```

#### 4. **PaymentHistory** - To'lov Tarixi
```
- payment: To'lovga bog'lanish (ForeignKey)
- amount_paid: To'langan miqdori
- payment_method: To'lov usuli
- payment_date: To'lov sanasi (avtomatik)
- reference_number: Ish havolasi
- notes: Izohlar
- created_by: Kiritgan foydalanuvchi
```

---

## 🎯 Qanday Ishlash Kerak?

### 1. Oquvchi Uchun Chegirma O'rnatish

```
URL: /payments/discounts/create/

Shaklni to'ldirish:
1. Oquvchi tanlang
2. Chegirma turini tanlang:
   - Foiz: masalan 50%
   - Belgilangan miqdor: masalan 500,000 so'm
   - Tekin: butun ta'lim tekin
3. Sababni kiriting (faqirlik, sportchi, ijodiy talanta)
4. Tugash sanasini belgilang (ixtiyoriy)
5. Faol/Faol emas ni tanlang
```

### 2. Oylik To'lov Yaratish

```
URL: /payments/payments/create/

Shaklni to'ldirish:
1. Oquvchi tanlang
2. Oy va yilni ko'rsating
3. Asl miqdorni kiriting
4. ✨ Chegirma avtomatik hisoblanadi!
5. Payable Amount = Base Amount - Discount Amount
6. To'lov holatini belgilang (To'langan/Kutilmoqda)
```

### 3. Tezkor To'lov Qo'shish

```
URL: /payments/quick-payment/

Bu sahifa oquvchiga eng so'ngi to'lanmagan to'lovga miqdor qo'shish uchun:
1. Oquvchi tanlang
2. Miqdor kiriting
3. To'lov usulini tanlang
4. Ish havolasini kiriting (ixtiyoriy)
5. "To'lovni Qo'shish" tugmasini bosing
```

### 4. Oquvchi To'lovlarini Ko'rish

```
URL: /payments/student/<student_id>/payments/

Bu sahifada oquvchining:
- Jami to'lanishi kerak miqdor
- To'langan miqdor
- Qolgan miqdor
- Chegirma ma'lumotlari
- To'lov rejasi (agar mavjud bo'lsa)
- Barcha to'lovlarining tarixi
```

### 5. Dashboard

```
URL: /payments/dashboard/

Umumiy statistika:
- Jami miqdor
- To'langan miqdor
- Qolgan miqdor
- Holat bo'yicha statistika
- Oxirgi to'lovlar
```

---

## 🔧 Chegirma Hisoblash Formulalari

### Foiz Chegirmasi
```
Chegirma = (Base Amount × Discount Value) / 100
Payable = Base Amount - Chegirma
```

Misol:
- Base Amount = 1,000,000 so'm
- Chegirma = 50%
- Chegirma = (1,000,000 × 50) / 100 = 500,000 so'm
- Payable = 1,000,000 - 500,000 = 500,000 so'm

### Belgilangan Miqdor Chegirmasi
```
Chegirma = Discount Value (belgilangan)
Payable = Base Amount - Chegirma
```

Misol:
- Base Amount = 1,000,000 so'm
- Chegirma = 250,000 so'm (belgilangan)
- Payable = 1,000,000 - 250,000 = 750,000 so'm

### Tekin Ta'lim
```
Chegirma = Base Amount (hammasini bekor qilish)
Payable = 0 so'm
```

---

## 📝 Admin Interfeysi

### `/admin/` sayfasida:

1. **To'lovlar (Payments)**
   - Barcha to'lovlarini ko'rish
   - To'lovlarni filtrlash
   - Yangi to'lov yaratish
   - To'lovni tahrirlash

2. **Chegirmalar (Student Discounts)**
   - Oquvchilar chegirmalarini ko'rish
   - Chegirmalarni filtrlash
   - Yangi chegirma yaratish
   - Chegirmani tahrirlash

3. **To'lov Rejalaari (Payment Plans)**
   - Oylik to'lov rejalarini ko'rish
   - Rejalarni filtrlash
   - Yangi rejani yaratish

4. **To'lov Tarixi (Payment History)**
   - Barcha to'lovlar tarixini ko'rish
   - To'lov tarixini qidirish

---

## 📊 Statistika va Hisobotlar

### Dashboard Metrikalari

- **Jami Miqdor**: Barcha to'lovlarning jami miqdori
- **To'langan**: Barcha to'langan miqdor
- **Qolgan**: Hali to'lanmagan miqdor
- **To'lov Foizi**: (To'langan / Jami) × 100

### Chegirma Statistikasi

- **Tekin Ta'lim**: Tekin ta'lim berilgan oquvchilar soni
- **Chegirmali**: Turli chegirmalar berilgan oquvchilar soni

---

## 🔐 Xavfsizlik va Validatsiya

### Avtomatik Tekshiruv

1. Oquvchi, oy, yil kombinatsiyasi unique bo'lishi kerak
2. Chegirma foiz 0-100 oralida bo'lishi kerak
3. Paid amount payable amount'ni osib ketmasligi kerak
4. To'lov sanasi tugilma sanasindan kasa bo'lishi kerak

---

## 📱 Mobile-Friendly Interfeys

Barcha sahifalar responsive va mobil qurilmada yaxshi ishlaydi:
- ✅ Telefon
- ✅ Planshet
- ✅ Kompyuter

---

## 🚀 API Endpoints

```
GET     /payments/                          # To'lovlar ro'yhati
GET     /payments/<id>/                     # To'lov detalyalari
POST    /payments/create/                   # Yangi to'lov
POST    /payments/<id>/edit/                # To'lovni tahrirlash
POST    /payments/<id>/delete/              # To'lovni o'chirish

GET     /payments/discounts/                # Chegirmalar ro'yhati
POST    /payments/discounts/create/         # Yangi chegirma
POST    /payments/discounts/<id>/edit/      # Chegirmani tahrirlash
POST    /payments/discounts/<id>/delete/    # Chegirmani o'chirish

GET     /payments/student/<id>/payments/    # Oquvchi to'lovlari
GET     /payments/dashboard/                # Dashboard
GET     /payments/quick-payment/            # Tezkor to'lov
POST    /payments/quick-payment/            # Tezkor to'lov qo'shish
```

---

## 💡 Misol Stsenariylari

### Ssenariy 1: Faqir Oquvchi uchun Tekin Ta'lim

```
1. Admin /payments/discounts/create/ sayfasiga o'tadi
2. Oquvchi tanlaydi
3. Chegirma Turi = "Tekin"
4. Sababi = "Faqirlik"
5. Saqlaydi

Natija: Oquvchining barcha to'lovlari = 0 so'm
```

### Ssenariy 2: Sportchi Oquvchi uchun 50% Chegirma

```
1. Admin /payments/discounts/create/ sayfasiga o'tadi
2. Oquvchi tanlaydi
3. Chegirma Turi = "Foiz"
4. Chegirma Miqdori = 50
5. Sababi = "Sportchi"
6. Saqlaydi

Natija: Har oylik to'lov = (Asl Miqdor × 50) / 100
```

### Ssenariy 3: Oylik To'lov

```
1. Admin /payments/payments/create/ sayfasiga o'tadi
2. Oquvchi = "Ahmet"
3. Oy = "Yanvar"
4. Yil = 2024
5. Asl Miqdor = 1,000,000
6. Sistema avtomatik hisoblaydi:
   - Agar Ahmetga chegirma bo'lsa, uni hisoblab chiqadi
   - Payable = 1,000,000 - Chegirma
7. To'lovni saqlaydi
```

### Ssenariy 4: Tezkor To'lov

```
1. Admin /payments/quick-payment/ sayfasiga o'tadi
2. Oquvchi = "Fatima"
3. To'lov miqdori = 500,000
4. To'lov Usuli = "Naqd"
5. Ish Havolasi = "CHK-12345"
6. Bosadi

Natija: 
- Fatimanin so'ngi to'lanmagan to'loviga 500,000 qo'shiladi
- Agar tamom bo'lsa, holati "To'langan" ga o'zgaradi
- Agar qisman bo'lsa, holati "Qisman to'langan" ga o'zgaradi
```

---

## 🐛 Masalalarni Hal Qilish

### Muammo: "Chegirma hisoblalmadi"
**Yechim**: Oquvchi uchun chegirma o'rnatilganligini tekshiring

### Muammo: "To'lov yaratalmadi"
**Yechim**: Oquvchi, oy, yil kombinatsiyasini tekshiring - unique bo'lishi kerak

### Muammo: "Tezkor to'lov ishlamadi"
**Yechim**: Oquvchining to'lanmagan to'lovi bo'lganligini tekshiring

---

## 📞 Qo'llab-Quvvatlash

Agar masalalar bo'lsa yoki savol bo'lsa, admin'ga murojaat qiling.

---

**Versiya**: 1.0  
**Joylashgan**: c:\Users\user\Downloads\Telegram Desktop\gimna\payments\  
**Oxirgi Yangilanish**: 2024-05-20
