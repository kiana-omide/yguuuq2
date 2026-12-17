# راهنمای Mini App و شبیه‌ساز تلگرام

## فایل‌ها

- `app/web/static/miniapp/index.html`: رابط مشتری.
- `app/web/static/miniapp/assets/app.css`: Design Tokens، Glass UI و واکنش‌گرایی.
- `app/web/static/miniapp/assets/app.js`: ناوبری پنج‌تب، فرم‌ها، Preview interactions و FA/EN/RU.
- `app/web/static/miniapp/telegram-simulator.html`: شبیه‌ساز قاب چت تلگرام که Mini App را در iframe باز می‌کند.

## اجرای محلی

از ریشه پروژه می‌توان شبیه‌ساز را مستقیماً در مرورگر باز کرد:

`app/web/static/miniapp/telegram-simulator.html`

صفحه مستقل Mini App:

`app/web/static/miniapp/index.html`

پس از اجرای پروژه روی سرور:

- Mini App: `https://YOUR-DOMAIN/miniapp/`
- شبیه‌ساز: `https://YOUR-DOMAIN/miniapp/simulator`
- Health: `https://YOUR-DOMAIN/health`

## تب‌ها

ترتیب Tab Bar از راست به چپ در زبان فارسی دقیقاً چنین است: پشتیبانی، سرویس‌ها، خانه، خرید، حساب کاربری. صفحه خانه در بارگذاری اولیه انتخاب می‌شود.

## نکته بسیار مهم درباره داده‌ها

این نسخه یک **Preview تعاملی** است. کارت سرویس، محصول، تیکت، حجم و نام نمایشی، داده واقعی مشتری نیستند. دکمه‌ها عملیات مالی یا پنلی انجام نمی‌دهند. هیچ Subscription URL واقعی در UI تعریف نشده است.

برای Production باید APIهای واقعی و قراردادشان اضافه شوند؛ سپس:

1. Backend مقدار `Telegram.WebApp.initData` را با HMAC رسمی اعتبارسنجی کند و `auth_date` قدیمی را رد کند.
2. هویت کاربر از سمت سرور تعیین شود، نه از `initDataUnsafe` یا User ID ارسالی کلاینت.
3. همه استعلام‌ها و عملیات خرید، پرداخت، سرویس، QR و تیکت روی Backend و با کنترل مالکیت انجام شوند.
4. مبلغ و تخفیف فقط در Backend محاسبه شوند.
5. لینک اشتراک در log، analytics یا URL عمومی قرار نگیرد.
6. تمام صفحات در Telegram Android/iOS/Web و viewportهای ۳۲۰ تا ۴۳۰ پیکسل آزمایش شوند.

## پیکربندی منوی تلگرام

متغیر محیطی `WEB_APP_URL` باید URL عمومی HTTPS همراه مسیر `/miniapp/` باشد. نمونه:

`WEB_APP_URL=https://your-domain.up.railway.app/miniapp/`

در صورت نبود این متغیر، منوی دستورهای استاندارد تلگرام دست‌نخورده باقی می‌ماند. با تنظیم آن، دکمه منوی چت به Web App تبدیل می‌شود و دستور `/app` نیز یک دکمه Web App می‌فرستد.
