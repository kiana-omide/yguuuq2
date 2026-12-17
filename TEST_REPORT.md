# گزارش تست این بسته

**محیط:** Python موجود در محیط کار، aiohttp نصب‌شده، Node.js موجود. نصب وابستگی کامل پروژه موفق نشد.

| مورد | نتیجه | شواهد |
|---|---|---|
| GET `/health` | PASS | پاسخ HTTP 200 و بدنه حاوی `emad-viva-storebot` |
| GET `/miniapp/` | PASS | پاسخ HTTP 200 و وجود تب Home در HTML |
| GET `/miniapp/simulator` | PASS | پاسخ HTTP 200 و وجود عنوان شبیه‌ساز و دکمه launch |
| GET `/miniapp` | PASS | پاسخ Redirect به `/miniapp/` |
| GET `/miniapp/assets/app.css` | PASS | پاسخ HTTP 200 و وجود استایل tab indicator |
| GET `/miniapp/assets/app.js` | PASS | پاسخ HTTP 200 و وجود منطق تغییر زبان |
| اعتبارسنجی `WEB_APP_URL` | PASS | HTTPS عمومی پذیرفته شد؛ HTTP عمومی رد شد؛ localhost مجاز ماند |
| `node --check app/web/static/miniapp/assets/app.js` | PASS | بدون خطای نحوی |
| `python -m compileall -q app tests` | PASS | بدون خطای نحوی Python |
| مرورگر Chromium (DOM interaction) | PASS | Home پیش‌فرض، پنج تب، تغییر زبان EN، انتخاب پلن، فرم حجم دلخواه/نام و فرم تیکت نمونه؛ بدون Runtime Error. CSS و JS اصلی پروژه بارگذاری شدند. |
| اجرای کامل iframe شبیه‌ساز در مرورگر | NOT RUN | Navigation محلی Chromium در این محیط توسط سیاست اجرا مسدود شد؛ صفحه simulator و مسیرهای HTTP آن جداگانه با 200 بررسی شدند. |
| کل `pytest` | BLOCKED / NOT RUN | `aiogram` و `aiosqlite` نصب نبودند؛ `pip install -r requirements-dev.txt` به‌علت DNS/network failure انجام نشد. |
| PostgreSQL migration و Integration واقعی | NOT RUN | دسترسی دیتابیس آزمایشی در این اجرا فراهم نبود. |
| Bot API / منوی Web App واقعی | NOT RUN | Bot Token و محیط Telegram متصل در اختیار اجرای تست نبود. |

**تفسیر:** PASSهای بالا فقط Smoke Test مسیرهای HTTP، تنظیمات و بررسی syntax هستند؛ به معنی موفقیت جریان خرید/پرداخت یا آمادگی Production نیستند.
