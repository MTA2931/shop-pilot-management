# ShopPilot Management

<p align="center">
  <img src="app/static/images/logo.svg" alt="ShopPilot Logo" width="110">
</p>

<h3 align="center">مدیریت هوشمند فروشگاه‌ها و زیرساخت آن‌ها</h3>

<p align="center">
  یک پلتفرم مرکزی برای مدیریت، نظارت و سازمان‌دهی فروشگاه‌های مستقل ShopPilot
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-3.0+-000000?style=flat-square&logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Frontend-Vanilla%20JS-F7DF1E?style=flat-square&logo=javascript&logoColor=black" alt="JavaScript">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="License">
</p>

---

## درباره پروژه

**ShopPilot Management** یک سامانه مدیریتی مستقل برای کنترل و نظارت مرکزی بر فروشگاه‌های ساخته‌شده با ShopPilot است.

هدف این پروژه فراهم‌کردن یک محیط یکپارچه برای مدیریت فروشگاه‌ها، اطلاعات هاست، وضعیت دسترسی، سوابق پشتیبان‌گیری، درخواست‌های ایجاد فروشگاه و فعالیت مدیران سیستم است.

هر فروشگاه می‌تواند روی هاست و پایگاه داده مستقل خود فعالیت کند؛ درحالی‌که اطلاعات مدیریتی آن در پنل مرکزی ثبت و سازمان‌دهی می‌شود.

## امکانات

### مدیریت فروشگاه‌ها
- ثبت فروشگاه جدید
- مشاهده اطلاعات فروشگاه‌ها
- ویرایش اطلاعات و دامنه
- مدیریت وضعیت فروشگاه‌ها
- جست‌وجو و فیلتر فروشگاه‌ها

### مدیریت هاست و وضعیت سرویس‌ها
- ثبت اطلاعات هاست برای فروشگاه‌های موجود
- نمایش خودکار فروشگاه‌های ثبت‌شده در بخش هاست
- ثبت شرکت ارائه‌دهنده هاست
- ثبت دامنه و تاریخ انقضا
- بررسی وضعیت دسترسی وب‌سایت
- بررسی وضعیت SSL
- نمایش آخرین زمان بررسی

### مدیریت پشتیبان‌گیری
- ثبت سوابق پشتیبان‌گیری
- دسته‌بندی نوع بکاپ
- نمایش وضعیت عملیات
- ثبت تاریخ و اطلاعات فایل
- مشاهده تاریخچه بکاپ‌ها
- ثبت خطاهای عملیات

> توجه: ثبت اطلاعات بکاپ با اجرای واقعی عملیات پشتیبان‌گیری متفاوت است. قابلیت‌های واقعی بکاپ باید به سرویس اجرایی مربوطه متصل باشند.

### مدیریت فعالیت‌ها
- ثبت فعالیت مدیران
- مشاهده تاریخچه تغییرات
- شناسایی عامل هر عملیات
- ثبت زمان فعالیت
- مشاهده گزارش فعالیت‌های سیستم

### مدیریت درخواست‌های فروشگاه
- دریافت درخواست ایجاد فروشگاه
- بررسی درخواست‌ها
- تغییر وضعیت درخواست
- ثبت یادداشت مدیریتی
- پیگیری درخواست‌ها

### مدیریت مدیران و دسترسی‌ها

سیستم دارای سه سطح دسترسی است:

| نقش | سطح دسترسی |
|---|---|
| Admin | مشاهده اطلاعات و گزارش‌ها |
| Super Admin | مدیریت فروشگاه‌ها، هاست، بکاپ و درخواست‌ها |
| Developer | دسترسی کامل به سیستم و مدیریت مدیران |

تمام مجوزها باید در سمت سرور نیز بررسی شوند و صرفاً به مخفی‌کردن دکمه‌ها در رابط کاربری محدود نیستند.

## وب‌سایت عمومی

ShopPilot Management علاوه بر پنل مدیریت، دارای وب‌سایت معرفی محصول است.

بخش‌های عمومی:

- صفحه اصلی
- معرفی ShopPilot
- امکانات محصول
- راهنمای نحوه کار
- تماس با ما
- درخواست ایجاد فروشگاه
- ورود به پنل مدیریت

## تکنولوژی‌ها

| بخش | تکنولوژی |
|---|---|
| Backend | Python |
| Web Framework | Flask 3 |
| ORM | Flask-SQLAlchemy |
| Authentication | Flask-Login |
| Forms & CSRF | Flask-WTF |
| Database | SQLite |
| Migrations | Flask-Migrate |
| Frontend | HTML5 |
| Styling | CSS3 |
| Client-side Logic | Vanilla JavaScript |
| Template Engine | Jinja2 |

این پروژه بدون استفاده از React، Vue یا Angular توسعه داده می‌شود.

## ساختار پروژه

```text
ShopPilot-Management/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── extensions.py
│   │
│   ├── models/
│   ├── services/
│   ├── routes/
│   │
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   ├── images/
│   │   └── icons/
│   │
│   └── templates/
│       ├── public/
│       ├── auth/
│       └── admin/
│
├── instance/
├── migrations/
├── tests/
├── scripts/
│
├── requirements.txt
├── .env.example
├── .gitignore
├── config.py
├── run.py
└── README.md
```

## نصب و راه‌اندازی

### پیش‌نیازها

- Python 3.12 یا بالاتر
- pip
- Git

### 1. دریافت پروژه

```bash
git clone https://github.com/MTA2931/shop-pilot-management.git
cd shop-pilot-management
```

> آدرس مخزن را در صورت متفاوت بودن نام Repository اصلاح کنید.

### 2. ساخت محیط مجازی

در Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

در Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. نصب وابستگی‌ها

```bash
pip install -r requirements.txt
```

### 4. تنظیم متغیرهای محیطی

فایل نمونه را کپی کنید:

Windows:

```powershell
Copy-Item .env.example .env
```

Linux:

```bash
cp .env.example .env
```

سپس مقادیر موردنیاز را در فایل `.env` تنظیم کنید.

**نکته امنیتی:** برای محیط Production حتماً از `SECRET_KEY` تصادفی و امن استفاده کنید.

### 5. آماده‌سازی دیتابیس

در صورت استفاده از Flask-Migrate:

```bash
flask db upgrade
```

اگر پروژه از روش دیگری برای راه‌اندازی دیتابیس استفاده می‌کند، مطابق دستورات واقعی پروژه عمل کنید.

### 6. اجرای پروژه

```bash
python run.py
```

آدرس توسعه:

```text
http://127.0.0.1:5000
```

پنل مدیریت:

```text
http://127.0.0.1:5000/admin
```

## اجرای تست‌ها

برای اجرای تست‌های خودکار:

```bash
pytest
```

برای مشاهده جزئیات بیشتر:

```bash
pytest -v
```

تست‌ها باید از دیتابیس آزمایشی مستقل استفاده کنند.

## رابط کاربری

رابط کاربری با هدف ارائه تجربه‌ای ساده و حرفه‌ای طراحی شده است.

ویژگی‌های طراحی:

- پشتیبانی از زبان فارسی و RTL
- فونت Vazirmatn
- تم روشن و تاریک
- طراحی Responsive
- رابط کاربری مبتنی بر رنگ‌های ذغالی و سبز
- استفاده از HTML، CSS و JavaScript خالص

## معماری کلی

ShopPilot Management به‌عنوان مرکز مدیریت عمل می‌کند.

```text
                 ShopPilot Management
                         |
             Central Management Database
                         |
          +--------------+--------------+
          |              |              |
        Shop 1         Shop 2         Shop 3
          |              |              |
      Hosting 1      Hosting 2      Hosting 3
          |              |              |
      SQLite DB      SQLite DB      SQLite DB
```

هر فروشگاه می‌تواند پایگاه داده مستقل خود را داشته باشد.

اطلاعات ثبت‌شده در پنل مرکزی لزوماً به معنای دسترسی مستقیم به دیتابیس فروشگاه‌ها نیست. ارتباط عملیاتی با فروشگاه‌ها به API امن و زیرساخت مناسب نیاز دارد.

## امنیت

امنیت یکی از اصول اصلی توسعه این پروژه است.

موارد امنیتی مورد توجه:

- هش امن رمز عبور
- احراز هویت با Flask-Login
- محافظت CSRF
- کنترل دسترسی مبتنی بر نقش
- محدودسازی تلاش‌های ورود
- استفاده از Environment Variables
- اعتبارسنجی ورودی‌ها
- جلوگیری از دسترسی غیرمجاز
- محافظت در برابر SSRF در بررسی وضعیت دامنه‌ها
- ثبت فعالیت‌های مدیریتی بدون ذخیره اطلاعات حساس

## توسعه‌دهنده

<p align="center">
  <strong>Developed by MTA</strong>
  <br>
  <a href="https://github.com/MTA2931">GitHub Profile</a>
  <br>
  <a href="https://github.com/MTA2931/shop-pilot-management">Project Repository</a>
</p>

---

<p align="center">
  <strong>ShopPilot Management</strong>
  <br>
  مدیریت متمرکز، ساده‌تر و حرفه‌ای‌تر فروشگاه‌ها.
  <br><br>
  Copyright © 2026 MTA
</p>