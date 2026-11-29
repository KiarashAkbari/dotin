# کنارگذاشته: Q4 با جست‌وجوی نامرتب (تا 2026-11-29)

`q4-unsorted-probes-20261129/q4_top_sellers.sql` همان `sql/queries/q4_top_sellers.sql` در کامیت `47957c1` است و بی‌تغییر نگه داشته شده است.

روی ThinkPadِ دانشجو (2026-11-29، PostgreSQL 16.15) هر ۱۵ اجرای آن بالای ۲۰۰ms بود (میانه 210.9، بیشینه 212.4ms؛ `data/curated/evidence/benchmark-final.json` در کامیت `4c92ce9`). در پلن آن، orders برای هر یک از 21,587 کالا جست‌وجو می‌شد و `ix_order_reviews_order_score` برای 18,908 سفارش به ترتیبِ جدول hash، یعنی بی‌ترتیب. نسخهٔ جایگزین جفت‌های (سفارش، فروشنده) را پیش از جست‌وجو یکتا و به ترتیب `order_id` مرتب می‌کند (`report.md` بخش ۴، «اصلاح Q4»).

عددهای سندباکس (میانه / بیشینه، ms): این نسخه 163.1 / 164.6 و نسخهٔ جدید 142.5 / 143.5 در دیتابیس `C`، و 194.8 / 198.0 در برابر 143.0 / 145.7 (همراه `COLLATE "C"` شناسه‌ها) در دیتابیس ICU `en-US`. شاهد: `docs/evidence/q4-tuning-sandbox-2026-11-29.json`.

این فایل نگه داشته شده چون `test_q4_rewrite_keeps_the_rows_of_the_baseline_and_previous_version` خروجی نسخهٔ جدید را با آن مقایسه می‌کند.
