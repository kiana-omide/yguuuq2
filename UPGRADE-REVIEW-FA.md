# گزارش بازبینی و ارتقای EMAD × VIVA StoreBot

## ورودی‌ها

- سورس: `EMAD-Viva-StoreBot-UPGRADED.zip`
- مشخصات: `EMAD_VIVA_MASTER_IMPLEMENTATION_PROMPT_FA.txt`
- پروژه روی همان ساختار استخراج و تغییر داده شد؛ ZIP ورودی حفظ شده است.

## تغییرات قبلی که در سورس ورودی وجود داشتند

از جمله Migration `0003_customer_controls_and_trial_audit`، تاریخچه تست، محدودیت کاربر، عضویت زنده، قفل Polling در PostgreSQL، گزارش کمیسیون و متادیتای رسید. جزئیات در `IMPLEMENTATION_AUDIT.md` آمده است.

## تغییرات این ارتقا

- Mini App واقعی HTML/CSS/JS با پنج تب پشتیبانی، سرویس‌ها، خانه، خرید و حساب کاربری اضافه شد.
- طراحی Glassmorphism واکنش‌گرا و ترجمه پایه FA/EN/RU همراه RTL/LTR اضافه شد.
- صفحه شبیه‌ساز تلگرام اضافه شد که Mini App را در iframe اجرا می‌کند.
- Health server مسیرهای `/miniapp/`، `/miniapp/simulator` و assets را ارائه می‌کند.
- متغیر اختیاری `WEB_APP_URL` و فرمان `/app` اضافه شدند؛ با تنظیم URL، Menu Button تلگرام به Web App تغییر می‌کند.
- فایل کامل پرامپت به ریشه ZIP اضافه شد.

## وضعیت محدودیت‌ها

Mini App در این بسته Preview تعاملی است و هنوز داده‌های واقعی را از Backend دریافت نمی‌کند. خرید، قیمت‌گذاری، پرداخت، کیف پول، تیکت، QR و سرویس نمونه‌اند. HMAC validation برای `initData`، API تجاری امن و کنترل مالکیت باید پیش از عرضه واقعی پیاده‌سازی شوند.

اتصال EMAD واقعی و Multi-Panel مسدود است؛ Dashboard URL معادل API نیست و OpenAPI/credential آزمایشی هر پنل در اختیار نبود. endpoint یا شیوه احراز هویت حدس زده نشده است.

## تست‌ها

- Smoke test با aiohttp برای `/health`، `/miniapp/`، `/miniapp/simulator` و فایل‌های CSS/JS: موفق.
- `node --check` برای JavaScript: موفق.
- `python -m compileall -q app tests`: موفق.
- کل pytest: اجرا نشد؛ `aiogram` و `aiosqlite` نصب نبودند و دسترسی شبکه برای نصب وابستگی‌ها برقرار نشد.

این بسته به GitHub Push یا Production Deploy نشده است.
