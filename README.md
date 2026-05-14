# Buxoro Gimnaziyasi ERP — 1-qism Skeleton

Bu loyiha Django asosidagi ERP tizimning boshlang'ich ishlaydigan versiyasi.

## Ishga tushirish

Windows PowerShell/CMD:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Brauzerda oching:

```text
http://127.0.0.1:8000/
```

Superuser username/paroli bilan login qilasiz.

## Hozir bor qismlar

- Login
- Logout
- Dashboard
- Dark/green ERP dizayn skeleton
- accounts app
- dashboard app

Keyingi bosqich: custom user role tizimi: admin, director, teacher, parent, student.
