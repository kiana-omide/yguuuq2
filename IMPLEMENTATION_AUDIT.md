# ممیزی پروژه EMAD × VIVA StoreBot

**مبنای ممیزی:** فایل `EMAD-Viva-StoreBot-UPGRADED.zip` و پرامپت تحویلی `EMAD_VIVA_MASTER_IMPLEMENTATION_PROMPT_FA.txt`.

## جمع‌بندی سورس ورودی

- ZIP ورودی شامل ۹۵ فایل (پیش از اضافه‌شدن این مستندات و Mini App) و ۸۲ فایل Python بود.
- پروژه Python 3.12، Aiogram 3، SQLAlchemy 2، Alembic، PostgreSQL/asyncpg و HTTPX است.
- نقطه ورود `app/main.py` است؛ Bot، قفل Polling، Migration، Worker و Health server در یک process بالا می‌آیند.
- لایه‌های بات در `app/bot/`، سرویس‌های تجاری در `app/services/`، مدل‌ها و Repositoryها در `app/database/` و تنظیمات در `app/config/` قرار دارند.
- Migrationهای موجود ورودی: `0001_initial.py`، `0002_wallet_referral_membership.py` و `0003_customer_controls_and_trial_audit.py`.
- تست‌های موجود با pytest در `tests/` قرار دارند. اجرای کامل آن‌ها در این محیط منوط به نصب وابستگی‌های پروژه است.

## وضعیت قابلیت‌ها بر اساس شواهد سورس

| قابلیت | وضعیت ممیزی | شواهد / محدودیت |
|---|---|---|
| ربات Aiogram و منوی Reply | PARTIAL | Routerها و Reply Keyboard موجودند؛ منوی فعلی بیش از هفت گزینه دارد و با ساختار هفت‌گزینه‌ای پرامپت منطبق نیست. |
| عضویت اجباری و getChatMember | PARTIAL | Middleware و `MembershipService` وجود دارند؛ تست‌های اختصاصی در `tests/test_membership_and_menu.py` نوشته شده‌اند. |
| سفارش و پرداخت Stars | PARTIAL | مدل‌ها، handlerها و `PaymentService` وجود دارند؛ تست انتهابه‌انتها در این اجرای محلی باید اجرا شود. |
| کیف پول و دفتر تراکنش | PARTIAL | `wallet_service.py` و مدل‌های مرتبط وجود دارند؛ تکمیل و تطبیق با Ledger غیرقابل حذفِ مشخص‌شده در پرامپت نیازمند ممیزی جداگانه است. |
| تاریخچه و محدودیت کاربر / تست | PARTIAL | Migration `0003`، `TrialHistory`، سرویس تست و کنترل ادمین وجود دارند. |
| زیرمجموعه‌گیری | PARTIAL | `referral_service.py` و handlerهای مرتبط وجود دارند. |
| قفل Polling | PARTIAL | `app/services/polling_lock.py` قفل مبتنی بر PostgreSQL را پیاده می‌کند. |
| پنل خارجی EMAD | BLOCKED | فقط یک `EMAD_PANEL_URL`/کلید در تنظیمات فعلی دیده می‌شود؛ OpenAPI و قرارداد واقعی نسخه نصب‌شده در ورودی نیست. |
| Multi-Panel واقعی | BLOCKED | مدل/Adapter/Registry چندپنلی مستقل در ورودی شناسایی نشد. |
| تمدید و افزایش حجم از API | BLOCKED | route واقعی پنل و پشتیبانی endpointها تأیید نشده است. |
| انتخاب حجم دلخواه و نام سرویس | NOT_STARTED | پیاده‌سازی سرتاسری و قابل تأیید در سورس فعلی شناسایی نشد. |
| Telegram Mini App پیش از این ارتقا | NOT_STARTED | پوشه یا صفحه Web App در ZIP ورودی وجود نداشت. |
| شبیه‌ساز تلگرام | NOT_STARTED | وجود نداشت؛ در این ارتقا اضافه شد. |
| چندزبانه FA/EN/RU | NOT_STARTED | فایل ترجمه و مسیر Locale کامل در ورودی یافت نشد؛ ترجمه پایه UI نمایشی اکنون اضافه شده است. |
| پنل مدیریت وب | NOT_STARTED | پنل وب مدیریتی مطابق مشخصات پرامپت در ورودی وجود نداشت. |

## تغییرات اعمال‌شده در این مرحله

- اضافه‌شدن Mini App واکنش‌گرا با پنج تب مرتب‌شده دقیقاً به شکل پشتیبانی، سرویس‌ها، خانه، خرید و حساب کاربری.
- اضافه‌شدن صفحات خانه، سرویس‌ها، خرید پلن/حجم دلخواه، حساب و پشتیبانی به‌عنوان رابط Preview.
- اضافه‌شدن انتخاب زبان فارسی/انگلیسی/روسی و سوییچ RTL/LTR در UI.
- اضافه‌شدن شبیه‌ساز HTML تلگرام با دکمه بازکردن Mini App داخل قاب چت و حالت تمام‌صفحه.
- ارائه صفحات از Health server فعلی در مسیرهای `/miniapp/` و `/miniapp/simulator` و فایل‌های استاتیک `/miniapp/assets/`.
- اضافه‌شدن `WEB_APP_URL` اختیاری؛ در صورت تنظیم، دکمه منوی تلگرام به Mini App اشاره می‌کند و دستور `/app` نیز لینک Web App را می‌فرستد. Reply Keyboard هفت‌گزینه‌ای موجود تغییر داده نشده است.
- کپی فایل اصلی پرامپت در ریشه پروژه.

## موارد خارج از محدوده / مسدود

- Mini App جدید هنوز به API تجاری متصل نیست؛ سرویس/تیکت/پلن موجود در HTML داده نمونه‌اند و پرداخت، خرید، کیف پول و QR واقعی اجرا نمی‌کنند.
- اعتبارسنجی HMAC مربوط به `Telegram.WebApp.initData`، نشست امن کاربر و APIهای مالکیت‌محور در Backend این ارتقا ایجاد نشده‌اند؛ بنابراین Mini App برای فروش واقعی آماده نیست.
- اتصال چند پنل و API دوم/اول به دلیل نبود OpenAPI و credential آزمایشی، BLOCKED است؛ از روی Dashboard URL هیچ route یا auth فرض نشده است.
- سیاست پرداخت داخل تلگرام باید با مستندات روز Telegram Stars و تنظیم نهایی تطبیق داده شود؛ وجود کد قدیمی پرداخت به‌تنهایی مجوز فعال‌سازی نیست.
- GitHub/Production در این محیط تغییر نکرده‌اند؛ فقط فایل ZIP محلی ساخته می‌شود.
