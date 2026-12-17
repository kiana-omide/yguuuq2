# راهنمای Deploy روی Railway

## متغیرهای محیطی

متغیرهای قبلی پروژه را مانند قبل نگه دارید: `BOT_TOKEN`، `ADMIN_ID`، `EMAD_API_KEY` و `DATABASE_URL`. مقدارهای محرمانه را داخل فایل ZIP یا GitHub ذخیره نکنید.

متغیر تازه:

| متغیر | وضعیت | نمونه |
|---|---|---|
| `WEB_APP_URL` | اختیاری | `https://your-domain.up.railway.app/miniapp/` |

این آدرس باید HTTPS عمومی باشد. برای Preview محلی، `http://localhost:8080/miniapp/` قابل قبول است؛ Telegram Web App روی سرور عمومی به HTTPS نیاز دارد.

## مسیر اجرا

1. سورس پروژه را در سرویس Railway قرار دهید و PostgreSQL موجود را متصل نگه دارید.
2. متغیرهای محیطی را در Railway Variables تنظیم کنید.
3. مقدار `WEB_APP_URL` را با دامنه نهایی سرویس و مسیر `/miniapp/` پر کنید.
4. یک replica برای Polling نگه دارید.
5. Deploy کنید و `GET /health` را بررسی کنید.
6. `/miniapp/` و `/miniapp/simulator` را در مرورگر باز کنید.
7. در گفتگوی خصوصی ربات دستور `/app` را اجرا کنید یا دکمه Menu را بزنید.

## هشدار انتشار

این نسخه Mini App نمایشی است و به Backend فروش متصل نیست. تا زمان پیاده‌سازی و تست احراز هویت initData، API کاتالوگ، سفارش، پرداخت، کیف پول، سرویس و تیکت، فروش واقعی را از Mini App فعال نکنید.
