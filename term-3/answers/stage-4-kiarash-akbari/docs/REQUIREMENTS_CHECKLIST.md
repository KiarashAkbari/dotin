# چک‌لیست الزامات چالش نهایی (مرحلهٔ ۴)

این فایل «آنچه واقعاً در درخت هست» را از «آنچه صورت‌مسئله خواسته» جدا می‌کند. هر بند: شناسه، ارجاع به
صورت‌مسئله، وضعیت، و شاهدی که در همین پوشه پیدا می‌شود. همهٔ مسیرها نسبت به
`term-3/answers/stage-4-kiarash-akbari/` اند. هیچ عددی این‌جا نوشته نشده که در یک فایل شاهد
(`docs/evidence/…`) یا خروجیِ ذخیره‌شدهٔ یک نوتبوک نباشد؛ هر عدد کنار فایلش آمده.

**وضعیت این نسخه:** بازنویسیِ کامل روی شاخهٔ `fix/stage-4-finish` (۲۰۲۶-۱۱-۲۷). نسخهٔ قبلی این فایل
وضعیتِ فاز ۰ تا ۴ را نگه داشته بود («`src/` وجود ندارد» و مانند آن) و دیگر با درخت نمی‌خواند. شاهدهای
اجرایی از سندباکس‌اند: PostgreSQL 16.4، ۲ vCPU، Olistِ کاملِ عمومی، IBGEِ زنده؛ به‌جز شاهدهای
`*.rash-ThinkPad-L14-Gen-1-2026-11-28.*` که اجرای خودِ دانشجو روی ThinkPadش در ۲۰۲۶-۱۱-۲۸ است (بندهای ۱.۱، ۱.۳، ۸.۵)، و شاهدهای `*.thinkpad-2026-11-29-*` و `*.rash-ThinkPad-L14-Gen-1-2026-11-29-integrated.*` که اجرای او روی شاخهٔ ترکیبی در ۲۰۲۶-۱۱-۲۹ است (بندهای ۱.۴، ۵.۳). اگر `git log -1` چیزی
جدیدتر از این دور می‌گوید، بندهای «انجام‌شده» باید دوباره با فایل‌شان سنجیده شوند.

سه وضعیت مجاز:

| واژه | یعنی |
|---|---|
| انجام‌شده | در همین درخت هست و با خواندن فایل یا اجرای تست تأیید شده |
| باز | الزام است و چیزی در درخت برآورده‌اش نمی‌کند |
| نامشخص | بخشی‌اش هست، یا نتیجه به اجرایی گره خورده که فقط روی ماشین دانشجو/ارزیاب معنا دارد |

مخفف ارجاع‌ها: `00` = راهنمای تحویل (`../stage-1-kiarash-akbari/files-given/00_Delivery_Guide.txt`)،
`04` = صورت‌مسئلهٔ چالش نهایی، `02`/`03` = چالش‌های مرحلهٔ ۲ و ۳. `04 §۱`…`04 §۷` هفت زیربخشِ «آنچه باید
تحویل داده شود»، `§معماری` = «معماری الزامی سامانه»، `§پذیرش` = چک‌لیست ۱۰ سطریِ «معیار پذیرش»،
`§تحویل` = «تحویل این چالش»، `§منابع` = «منابع داده»، `§تعریف` = «تعریف دقیق مسئله».
شناسه‌ها در کد با رقم ASCII (`4.1`) و این‌جا با رقم فارسی (`۴.۱`) نوشته می‌شوند؛ یکی‌اند
(`src/capstone/chain.py`، `src/capstone/doctor.py`، `src/capstone/config.py` به همین شناسه‌ها ارجاع می‌دهند).

## ۱. پیش‌شرط‌ها و وزن‌ها

- **۱.۱** · انجام‌شده (ماشین دانشجو + سندباکس) — `04 §پذیرش` سطر ۱ + `00 §۸`: پروژه روی ماشین ارزیاب اجرا شود.
  شاهد: روی ThinkPadِ دانشجو از دیتابیسِ خالی ۷ از ۷ گام `ok` و `chain exit: 0` (`docs/evidence/chain-run-manifest.rash-ThinkPad-L14-Gen-1-2026-11-28.json`،
  `docs/evidence/chain-run-log.rash-ThinkPad-L14-Gen-1-2026-11-28.txt`)؛ در سندباکس هم ۷ از ۷ (`docs/evidence/chain-run-manifest.json`، `docs/evidence/chain-run-log.jsonl`).
  ماشینِ خودِ ارزیاب را هیچ‌کدام نمی‌سنجد؛ دستورش در `README.md` بخش «راه‌اندازی».
- **۱.۲** · انجام‌شده — `04 §وزن ارزیابی`: وزن‌ها (نشت ۲۵٪، یکپارچگی ۲۰٪، مهندسی ۲۰٪، مدل ۱۵٪، گزارش ۱۵٪،
  غیرفنی ۵٪). شاهد: `ROADMAP.md` §۰.
- **۱.۳** · انجام‌شده (ماشین دانشجو + سندباکس) — `04 §معماری` بند ۵: کل زنجیره ≤ ۴۵ دقیقه با زمانِ هر حلقه.
  شاهد: `docs/evidence/chain-run-manifest.rash-ThinkPad-L14-Gen-1-2026-11-28.json` — ۲۳۶٫۲ ثانیه (`seconds_used` 236.226)، `over_budget: false`، زمانِ جدای هر گام؛
  سندباکس: `docs/evidence/chain-run-manifest.json` — ۱۲۷٫۴ ثانیه؛
  سقف از `config/capstone.default.toml` (`budget.chain_minutes`).
- **۱.۴** · انجام‌شده (ماشین دانشجو، برقِ شهری؛ حاشیهٔ کم) — `04 §معماری` بند ۲: کوئری ویژگی < ۵۰۰ ms با پلن.
  سقف روی این ماشین با این تعداد تکرار، با برقِ شهری، برقرار است؛ حاشیه کم است (بدترین تکرار ۴۹۸٫۱ ms، ۱٫۹ ms زیرِ سقف)؛ روی باتری نخستین تکرارهای سرد از ۵۰۰ ms گذشتند.
  ماشین دانشجو، شاخهٔ ترکیبی، ۲۰۲۶-۱۱-۲۹: تحلیلگرِ ۳۰ تکراری روی برق، بعد از `ANALYZE` بهترین ۴۱۹٫۸، بدترین ۴۹۸٫۱ ms، ۳۰ از ۳۰ زیر سقف،
  پلن کامل و حکمِ «the ceiling is met on this machine at this repeat count» در `docs/evidence/ceiling-feature-analysis.thinkpad-2026-11-29-ac.txt`؛
  زنجیرهٔ همان روز، گامِ `features` بهترین ۴۴۵٫۴ ms از ۵ تکرار (`docs/evidence/chain-run-log.rash-ThinkPad-L14-Gen-1-2026-11-29-integrated.txt`).
  سندباکس (ثانوی): `docs/evidence/ceiling-feature-analysis.sandbox-2026-11-27.txt`، بهترین ۳۵۷٫۲ ms، ۱۵ از ۱۵ زیر سقف.
  جزئیات: بند ۵.۳، `report.md` §۸ و `decisions.md` §۴۳.
- **۱.۵** · انجام‌شده — `00 §۶`: ابزار بیرون از دامنه فقط با توضیح. شاهد: `requirements.txt` (همه `==`)؛
  ابزارها pandas/scikit-learn/psycopg/matplotlib/scipy و package مرحلهٔ ۱؛ بخش AI usage در `report.md`.
- **۱.۶** · انجام‌شده — `00 §۳`: هیچ عددی ساخته نشود. شاهد: `report.md`، `manager_summary.md` و
  `README.md` فقط از فایل‌های `docs/evidence/` نقل می‌کنند؛ `tests/test_evidence_provenance.py` نمی‌گذارد شاهدی بی‌صدا
  بازنویسی شود. چیزی که اندازه گرفته نشده «اندازه گرفته نشده» نوشته شده (بخش آخر همین فایل).

## ۲. قواعد `00` روی این مرحله

- **۲.۱** · انجام‌شده — `00 §۲.۱` اجرای کامل در kernel تازه. شاهد: `scripts/build_exploration_notebook.py
  --execute --kernel` و `scripts/build_system_notebook.py` هر دو نوتبوک را در kernel تازه اجرا و ذخیره می‌کنند.
- **۲.۲** · انجام‌شده — `00 §۲.۲` شماره‌های پیوسته ۱..N. شاهد: `tests/test_delivered_notebooks.py`.
- **۲.۳** · انجام‌شده — `00 §۲.۳` خروجی‌ها ذخیره. شاهد: همان تست (هیچ سلول کدِ بی‌خروجی، هیچ traceback).
- **۲.۴** · انجام‌شده — `00 §۲.۴` بدون مسیر مطلق. شاهد: همان تست (الگوی `/home`، `/Users`، `/tmp` …) و
  مسیرهای نسبی در `config/capstone.default.toml`.
- **۲.۵** · انجام‌شده — `00 §۲.۵` یک seed در ابتدا. شاهد: `SEED = config.model.random_seed` در اولین سلول کدِ
  هر دو نوتبوک؛ پین در `tests/test_delivered_notebooks.py`.
- **۲.۶** · انجام‌شده — `00 §۲.۶` منطق سنگین در `.py`. شاهد: `src/capstone/`؛ نوتبوک‌ها فقط `capstone` را صدا
  می‌زنند و `tests/test_exploration_notebook.py` (`test_the_code_cells_use_capstone_rather_than_a_parallel_query`)
  هر `SELECT` خامی را در سلول رد می‌کند؛ شمارش D1/D2 به `capstone.model.decision_counts` منتقل شد.
- **۲.۷** · انجام‌شده — `00 §۲.۷` هر بخش با Markdownِ راوی. شاهد: `docs/exploration_notebook_cells.md`،
  `docs/system_notebook_cells.md`؛ پین در `tests/test_delivered_notebooks.py`.
- **۲.۸** · انجام‌شده — `00 §۲.۸` سقف زمان. شاهد: بند ۱.۳.
- **۲.۹** · انجام‌شده — `00 §۲.۹` pinِ دقیق. شاهد: `requirements.txt` (تنها سطرِ بی‌`==`، `-e ../stage-1-kiarash-akbari`
  است که package مرحلهٔ ۱ را از همین مخزن نصب می‌کند).
- **۲.۱۰** · انجام‌شده — `00 §۲` مستندات فارسی، کد و commit انگلیسی. شاهد: `tests/test_stage4_layout.py`
  (`test_no_persian_in_the_python_sources`، `test_docstrings_are_english_sentences`).
- **۲.۱۱** · انجام‌شده — `00 §۳` پنج بخشِ گزارش. شاهد: `report.md` §۱ فهم مسئله، §۲ تصمیم‌ها (≥ ۱۰)،
  §۷ شکست‌ها، §۸ ریسک‌ها، §۹ «دو روز دیگر».
- **۲.۱۲** · انجام‌شده — `00 §۳` + `04 §تحویل`: ۸۰۰ تا ۱۵۰۰ کلمه. شاهد: `tests/test_stage4_layout.py` (`ReportLengthTest`،
  شمارش توکن‌های جداشده با فاصله در کل فایل)؛ جزئیاتِ بیرون‌آمده در `decisions.md` §۴۱.
- **۲.۱۳** · انجام‌شده — `00 §۳/§۴` هر عدد ردیابی‌پذیر. شاهد: هر عدد گزارش کنار فایل شاهدش آمده؛ D1/D2 در خروجیِ
  `01_exploration.ipynb`، نتیجه‌ها در `02_system.ipynb` از `docs/evidence/model-run.json`.
- **۲.۱۴** · انجام‌شده — `00 §۴` repo با history، بدون دادهٔ خام. شاهد: `.gitignore` (`data/raw/*`، `*.joblib`، …)
  و `tests/test_stage4_layout.py`.
- **۲.۱۵** · انجام‌شده — `00 §۵` راه‌حل از دستیار گرفته نشود. شاهد: `ROADMAP.md` §۱؛ انتخاب منبع با دانشجو (۱۲.۱).
- **۲.۱۶** · انجام‌شده — `00 §۷` بخش AI usage. شاهد: `report.md` بخش «AI usage»، تاریخچه در `docs/CHANGE_REPORT.md`.

## ۳. تعریف مسئله (`04 §تعریف`)

- **۳.۱** · انجام‌شده — واحد = سفارش، برچسب = امتیاز ۱ یا ۲. شاهد: `sql/003_feature_views.sql`
  (`capstone.v_order_label`)، `capstone.model.label_definition`، `decisions.md` §۱–۳.
- **۳.۲** · انجام‌شده — فقط اطلاعات تا `order_approved_at`. شاهد: `sql/002_time_guard.sql`، ممیزی بخش ۴.
- **۳.۳** · انجام‌شده — D1 (بدون `order_approved_at`). شاهد: `decisions.md` §۱، `no_approved_at` در
  `config/capstone.default.toml`؛ شمارش روی دیتابیس در خروجیِ `01_exploration.ipynb` (۱۶۰ سفارش، ۱۴۱ لغوشده) و
  `docs/evidence/phase1-decision-counts.txt`.
- **۳.۴** · انجام‌شده — D2 (بدون نظر). شاهد: `decisions.md` §۲، `no_review` در config، `capacity_all_approved` در
  `docs/evidence/model-run.json`؛ شمارش در `01_exploration.ipynb` (۷۶۸).
- **۳.۵** · انجام‌شده — D3 (چند نظر): `multi_review = "worst_score_wins"`. شاهد: `decisions.md` §۳،
  `docs/evidence/decision-impact.txt`.
- **۳.۶** · انجام‌شده — تقسیم زمانی با مرز موجه. شاهد: `split.boundary = 2018-05-31` در config، `decisions.md` §۴،
  `split` در `docs/evidence/model-run.json`؛ حساسیتِ مرز (۲۰۱۸-۰۶-۳۰ و ۲۰۱۸-۰۷-۳۱) در
  `docs/evidence/boundary-sensitivity.txt` و `decisions.md` §۴۰.
- **۳.۷** · انجام‌شده — معیار اصلی recall@10٪ (رتبه‌بندی). شاهد: `capstone.capacity.rank_then_select`،
  `docs/evidence/capacity-table.json`، `tests/test_capstone_capacity.py`.
- **۳.۸** · انجام‌شده — معیار دوم روی آخرین ماه و توضیح افت. شاهد: `drift_vs_model.last_full_month` در
  `docs/evidence/model-run.json` (۲۰۱۸-۰۸، recall ۰٫۲۰۶۰؛ ماه‌های زیر ۵۰۰ سطرِ برچسب‌دار داوری نمی‌شوند)،
  `report.md` §۳ و §۶، `02_system.ipynb`.
- **۳.۹** · انجام‌شده — شمارش واقعیِ تکلیف‌ها. شاهد: `docs/evidence/phase1-decision-counts.txt`، `01_exploration.ipynb`.

## ۴. ممیزی زمانی ستون‌ها (۲۵٪)

- **۴.۱** · انجام‌شده — `04 §۱` جدول کامل. شاهد: `docs/evidence/column_audit.csv` (۵۳ ستون، هر ۹ جدول)،
  `docs/evidence/column-audit-run.txt`، `python -m capstone audit --coverage --require-complete`.
- **۴.۲** · انجام‌شده — هیچ ستونی بیرون از ممیزی در مدل. شاهد: `capstone.audit.require_allowed`،
  `capstone.require_allowed` در `sql/002_time_guard.sql`، `tests/test_leak_gate.py`، `tests/test_capstone_sql_guards.py`
  (ایستا + زنده با `pg_depend` وقتی `CAPSTONE_DATABASE_URI` هست)؛ گام `load-audit` در زنجیره.
- **۴.۳** · انجام‌شده — شاهدِ اجراشدنی برای هر حکم. دو شاهد از سه (زمانِ پر شدن، همبستگی با `order_status`) روی هر ۵۳
  ستون: `scripts/audit_columns.py`، `docs/evidence/column-audit-run.txt`. سومی (معنای ستون): `docs/evidence/olist-column-descriptions.md`،
  توضیحِ ستون‌ها عیناً از زبانهٔ Data کگل (نمای Detail)، کپی‌شده در ۲۰۲۶-۱۱-۲۹ با مرورگرِ عامل؛ ۹ فایل، ۵۲ ستون. در `column_audit.csv`
  ۵۲ سطر این فایل را در ستونِ source نام می‌برند؛ `geolocation.geolocation_id` (ستونِ identity که DDLِ مرحلهٔ ۲ می‌افزاید و در هیچ CSVی نیست)
  «(a) not available» مانده و حکمش بر دو شاهدِ دیگر است. توضیح فقط معنا را می‌گوید، نه زمانِ پر شدن را؛ هیچ حکمی عوض نشد.
  پیش از این، فهرستِ فایل‌های API کگل فقط ۹ CSV بود و توضیحِ ستون‌ها خالی (`docs/evidence/olist-kaggle-files-2026-11-29.json`،
  `docs/evidence/olist-kaggle-metadata-2026-11-29.json`)؛ سابقه و روش: `docs/evidence/README.md`، بخش «Checklist 4.3».
- **۴.۴** · انجام‌شده — ≥ ۳ ستونِ وسوسه‌کننده نام‌برده. شاهد: `report.md` §۴، `decisions.md` §۱۰.
- **۴.۵** · انجام‌شده — مدل تقلبی و فاصله. شاهد: `docs/evidence/cheating-model-gap.txt` (فاصلهٔ recall@10٪: +۰٫۱۸۶۵)،
  `scripts/cheating_model_gap.py` (بیرون از زنجیره).
- **۴.۶** · انجام‌شده — تست ضدنشت از فاز ۲. شاهد: `tests/test_leak_gate.py`، `docs/evidence/leak-red-run.txt`،
  `docs/evidence/leak-green-run.txt`.
- **۴.۷** · انجام‌شده — دامِ `olist.v_delivered_orders` مرحلهٔ ۲ علامت خورده. شاهد: `sql/README.md` (فهرست دام‌ها).

## ۵. ویژگی‌ها (`04 §۲`)

- **۵.۱** · انجام‌شده — ≥ ۱۰ ویژگی از چند جدول در View. شاهد: `capstone.v_feature_frame` در
  `sql/003_feature_views.sql` (۲۹ ویژگی، ۶ جدولِ نام‌بردهٔ صورت‌مسئله)، `docs/feature_hypotheses.csv`.
- **۵.۲** · انجام‌شده — تجمیع‌های تاریخی فقط گذشته را می‌بینند، در خودِ SQL. شاهد: `RANGE … PRECEDING` در
  `sql/003_feature_views.sql`، توابع as-of در `sql/004_as_of_functions.sql` (از جمله تاریخچهٔ فروشنده)،
  `tests/test_capstone_features.py`.
- **۵.۳** · انجام‌شده (ماشین دانشجو، برقِ شهری؛ حاشیهٔ کم) — زمان‌گیریِ تکرارپذیر + `EXPLAIN (ANALYZE)`، < ۵۰۰ ms.
  سقف روی این ماشین با این تعداد تکرار، با برقِ شهری، برقرار است؛ حاشیه کم است (بدترین تکرار ۴۹۸٫۱ ms، ۱٫۹ ms زیرِ سقف)؛ روی باتری نخستین تکرارهای سرد از ۵۰۰ ms گذشتند.
  ابزار: `scripts/analyze_ceiling_feature.py --tag … --repeats 30` (قبل/بعد از `ANALYZE`، پلن). شاهدهای ماشین دانشجو، شاخهٔ ترکیبی، ۲۰۲۶-۱۱-۲۹:
  `docs/evidence/ceiling-feature-analysis.thinkpad-2026-11-29-ac.txt` (`.json` کنارش؛ برقِ شهری، پروفایلِ performance) — پیش از `ANALYZE` بهترین ۳۹۴٫۱، میانگین ۴۲۸٫۶، بدترین ۴۸۶٫۹ ms؛
  بعد از آن بهترین ۴۱۹٫۸، میانگین ۴۲۹٫۶، بدترین ۴۹۸٫۱ ms؛ هر دو ۳۰ از ۳۰ زیر سقف؛ پلن جابه‌جا نشد و برآورد ۹۹٬۲۸۲ در برابرِ ۹۹٬۲۸۱ (۰٫۰۰٪) بود، پس `ANALYZE` سهمی ندارد؛
  حکمِ ابزار «the ceiling is met on this machine at this repeat count». خواندن با انتقالِ سطرها (یک نمونه) ۸۷۸٫۰ / ۸۹۲٫۲ ms است؛ آمارِ داوری‌شده سطرها را روی سرور دور می‌ریزد.
  `docs/evidence/ceiling-feature-analysis.thinkpad-2026-11-29-int.txt` (باتری، همان روز) — پیش از `ANALYZE` بهترین ۴۱۶٫۴، میانگین ۵۱۶٫۵، بدترین ۷۲۷٫۲ ms و ۱۷ از ۳۰ زیر سقف
  (۱۳ تکرارِ اول ۵۸۲ تا ۷۲۷ ms، بعد حدود ۴۱۶ تا ۴۳۷)؛ بعد از آن بهترین ۳۹۷٫۳، میانگین ۴۳۲٫۴، بدترین ۴۸۷٫۵ ms و ۳۰ از ۳۰ زیر سقف. علتِ کندیِ تکرارهای اول سنجیده نشده.
  آمارِ داوری‌شدهٔ زنجیرهٔ همان روز (بهترینِ ۵ تکرار) ۴۴۵٫۴ ms است (`docs/evidence/chain-run-log.rash-ThinkPad-L14-Gen-1-2026-11-29-integrated.txt`).
  اجرای ۱۵ تکراریِ ۲۰۲۶-۱۱-۲۸ (`*.rash-ThinkPad-L14-Gen-1-2026-11-28.*`) تاریخچه است؛ چرا حکم عوض شد: `decisions.md` §۴۳.
  شاهدِ سندباکس: `docs/evidence/ceiling-feature-analysis.sandbox-2026-11-27.txt` (۳۵۷٫۲ ms). آستانه‌های این ابزار:
  `decisions.md` §۳۹، `docs/evidence/ceiling-threshold-derivation.txt`.
- **۵.۴** · انجام‌شده — یک جملهٔ فرضیه برای هر ویژگی. شاهد: `docs/feature_hypotheses.csv`، فهرست فارسی در `decisions.md` §۴۱، نمونه‌ها در `report.md` §۵.
- **۵.۵** · انجام‌شده — همهٔ DDL نسخه‌دار. شاهد: `sql/001`…`006`، `docs/evidence/sql-checksums.txt`.

## ۶. مدل و تصمیم ظرفیت‌محور (`04 §۳`)

- **۶.۱** · انجام‌شده — خط مبنای قاعده‌ای با عدد. شاهد: `rule_baseline` در `docs/evidence/model-run.json`
  («بیشترین قلم در سفارش»)، `report.md` §۳.
- **۶.۲** · انجام‌شده — دو خانوادهٔ مدل. شاهد: logreg ×۲ و HistGradientBoosting ×۲ در `selection` همان فایل؛
  `capstone.model.require_two_families`.
- **۶.۳** · انجام‌شده — سهمیهٔ ۱۰٪، نه آستانهٔ ۰٫۵. شاهد: `capstone.capacity`، `data/curated/followup_list.csv`
  (خروجی زنجیره؛ در Git نمی‌آید).
- **۶.۴** · انجام‌شده — جدول ۵/۱۰/۲۰٪ با کارِ اضافه و فاصله تا مدل تقلبی. شاهد: `docs/evidence/capacity-table.json`،
  `docs/evidence/cheating-model-gap.txt`، `report.md` §۳.
- **۶.۵** · انجام‌شده — CM مطلق + P/R/F1/AUC در نقطهٔ عملیاتی. شاهد: `evaluation.<model>.operating_point` در
  `docs/evidence/model-run.json`، `report.md` §۳، `02_system.ipynb`.
- **۶.۶** · انجام‌شده — پراکندگی ماهانه. شاهد: `drift_vs_model.monthly_recall` در همان فایل، `02_system.ipynb`.

## ۷. جابه‌جایی داده (`04 §۴`)

- **۷.۱** · انجام‌شده — مقایسهٔ توزیع‌ها. شاهد: PSI در `drift` و `drift_vs_model.top_shifted_features`
  (`docs/evidence/model-run.json`).
- **۷.۲** · انجام‌شده — آیا افت با جابه‌جایی توضیح داده می‌شود. شاهد: `report.md` §۶ (سازگاری، بدون ادعای علّی).
- **۷.۳** · انجام‌شده — پاراگرافِ «شش ماه بعد». شاهد: `report.md` §۶.

## ۸. مسیر پیش‌بینی و برش بسته (`04 §۵`)

- **۸.۱** · انجام‌شده — نقطهٔ ورود با همان اعتبارسنجی و آماده‌سازی. شاهد: `python -m capstone predict --input …`
  (`src/capstone/predict.py`)، loader مرحلهٔ ۱، همان Viewها؛ `tests/test_capstone_predict.py`.
- **۸.۲** · انجام‌شده — schema غلط → خطای روشن با نام فایل و ستون. شاهد: `tests/test_capstone_predict.py`.
- **۸.۳** · انجام‌شده (تمرین) — اجرای برش بسته. شاهد: `docs/evidence/sealed-cut-rehearsal.txt` (ماه ۲۰۱۸-۰۸:
  امتیازِ predict با امتیازِ گام مدل برای هر ۶٬۶۲۰ سفارش یکی است و recall@10٪ همان ۰٫۲۰۶۰)؛
  `scripts/sealed_cut_rehearsal.py`. هر snapshotِ `capstone.predict.SNAPSHOTS` دقیقاً یک بار تازه می‌شود؛ نگهبانش در
  `tests/test_capstone_sql_guards.py` است.
- **۸.۴** · انجام‌شده — زمانِ هر حلقه در manifest. شاهد: `docs/evidence/chain-run-manifest.json`.
- **۸.۵** · انجام‌شده (ماشین دانشجو + سندباکس) — آزمون روی محیط خالی. شاهد: همان manifest روی دیتابیسِ تازه‌ساخته،
  و `docs/evidence/chain-run-manifest.rash-ThinkPad-L14-Gen-1-2026-11-28.json` روی `capstone_run`ِ تازه‌ساختهٔ ماشین دانشجو؛
  `tests/test_end_to_end.py` روی دادهٔ ساختگی.

## ۹. تحویل‌های متنی و نوتبوک‌ها

- **۹.۱** · انجام‌شده — `01_exploration.ipynb`. اجراشده در kernel تازه، شماره‌های ۱..۹؛ سازنده:
  `scripts/build_exploration_notebook.py`؛ تست: `tests/test_exploration_notebook.py`، `tests/test_delivered_notebooks.py`.
- **۹.۲** · انجام‌شده — `02_system.ipynb`. سازنده: `scripts/build_system_notebook.py`؛ تست: `tests/test_delivered_notebooks.py`.
- **۹.۳** · انجام‌شده — `report.md` با ≥ ۱۰ تصمیم و بخش جدای نشت (§۴).
- **۹.۴** · انجام‌شده — `decisions.md` ≥ ۸ تصمیم با زمینه/گزینه‌ها/تصمیم/عوارض. شاهد: `decisions.md` (§۱ تا §۴۰)؛
  ساختار هر بلوک در `tests/test_stage4_layout.py` پین شده.
- **۹.۵** · انجام‌شده — `README.md` برای غریبه. شاهد: `README.md` (پیش‌نیاز، فایل URI با `umask 077`، زنجیره،
  پیش‌بینی، تست‌ها با و بدون DB، زمان‌گیری، ساخت نوتبوک‌ها)؛ `tests/test_stage4_layout.py`.
- **۹.۶** · انجام‌شده — جمع‌بندی یک‌صفحه‌ای غیرفنی. شاهد: `manager_summary.md`.

## ۱۰. کیفیت مهندسی و تاریخچه

- **۱۰.۱** · انجام‌شده — ≥ ۱۵ تست جدید. شاهد: `tests/` (بیش از ۵۰۰ تستِ این مرحله؛ شمارِ هر دور در گزارش تحویل).
- **۱۰.۲** · انجام‌شده — تست سرتاسری روی دادهٔ ساختگی تا پیش‌بینی. شاهد: `tests/test_end_to_end.py`،
  `tests/synthetic_olist.py`؛ به دیتابیسِ دورریختنی با `CAPSTONE_SMOKE_DATABASE_URI` و `CAPSTONE_SMOKE_ALLOW_DESTROY=1` نیاز دارد.
- **۱۰.۳** · انجام‌شده — تست ضدنشتی که واقعاً قرمز می‌شود. شاهد: `docs/evidence/leak-red-run.txt`،
  `docs/evidence/sql-guards-red-run.txt`.
- **۱۰.۴** · انجام‌شده — نشت الفبای بیگانه، طبقِ قاعدهٔ `00 §۲` (Markdown فارسی؛ نام متغیر/تابع، docstring و commit انگلیسی).
  شاهد: `tests/test_stage4_layout.py` — `test_no_persian_in_the_python_sources` (`.py`) و کلاس `ForeignAlphabetTest`: در هر `.md`/`.py`/`.ipynb`
  (منبع و خروجیِ ذخیره‌شدهٔ نوتبوک) فقط لاتین، فارسی و یونانیِ آماری، و نه شکل‌های عربیِ هم‌نما (U+064A، U+0643، U+0649 و ارقام عربیِ U+0660–U+0669)؛ نام‌های
  سلول‌های کد در `.ipynb` فقط ASCII؛ هر سلول Markdown فارسی. رشتهٔ فارسی داخل کد (مثلاً متنی که `display(Markdown(...))` نشان
  می‌دهد) نام نیست و قاعده منعش نکرده. اجرای قرمز دو نشت یافت (یای عربیِ U+064A در «عمدی»ِ `docs/exploration_notebook_cells.md` و `01_exploration.ipynb`،
  و در «بازترین»ِ `decisions.md`) که اصلاح شدند.
- **۱۰.۵** · انجام‌شده — تست‌های مراحل ۱ تا ۳ سبز. شاهد: `docs/evidence/stage1-suite-his-run.txt` و اجرای این دور
  (گزارش تحویل).
- **۱۰.۶** · انجام‌شده — ≥ ۲۵ commit پراکنده. شاهد: `git log -- term-3/answers/stage-4-kiarash-akbari`
  (بیش از ۹۰ commit، ۲۰۲۶-۱۱-۱۶ تا ۲۰۲۶-۱۱-۲۷).
- **۱۰.۷** · انجام‌شده — پیام commit انگلیسی، بدون دادهٔ خام.
- **۱۰.۸** · انجام‌شده — اسکلت واقعی `src/`، `tests/`، `sql/`، `scripts/`.

## ۱۱. یکپارچگی زنجیره (`04 §معماری`)

- **۱۱.۱** · انجام‌شده (Olist) / نامشخص (IBGE) — لایهٔ دریافت = package مرحلهٔ ۱. شاهد: `src/capstone/ingest.py`
  (verify و load با loader مرحلهٔ ۱، قرنطینه و manifest)؛ IBGE از `src/capstone/external.py` می‌آید نه loader
  مرحلهٔ ۱ — دلیلش `decisions.md` §۱۲.
- **۱۱.۲** · انجام‌شده — مدل فقط از Database می‌خواند. شاهد: `capstone.system.read_frame`، `capstone.model.read_frame`.
- **۱۱.۳** · انجام‌شده — یک فرمان. شاهد: `scripts/run_chain.py` (= `python -m capstone chain`)، `tests/test_run_chain.py`.
- **۱۱.۴** · انجام‌شده — MVهای مرحلهٔ ۲ بعد از `--reset` پر می‌مانند. شاهد: گام `load-database` و
  `docs/PHASE0_REPORT.md` §۱ ردیف ۷.
- **۱۱.۵** · انجام‌شده — View در برابر snapshot با عدد. شاهد: `decisions.md` §۶ و §۳۸،
  `docs/evidence/frame-join-once-sandbox.txt`.
- **۱۱.۶** · انجام‌شده — اختلافِ شمارِ `geolocation` بین فایل و دیتابیس (۱٬۰۰۰٬۱۶۳ → ۷۳۸٬۳۳۲) توضیح دارد: loaderِ مرحلهٔ ۱
  (`data_factory.database.load_olist` → `load_csv(..., deduplicate=True)` فقط برای `geolocation`) ردیف‌هایی را که هر پنج ستونِ CSV‌شان
  تکراری است کنار می‌گذارد؛ ۲۶۱٬۸۳۱ تکراریِ دقیق (`docs/evidence/phase1-full-load.txt`)، با بازشماریِ CSV در سندباکس (۲۰۲۶-۱۱-۲۹)
  هم همین. توضیح کنار هر سه لاگِ زنجیره در `docs/evidence/README.md`.

## ۱۲. منبع بیرونی (`04 §منابع` بند ۲)

- **۱۲.۱** · انجام‌شده — انتخاب منبع با دانشجو: IBGE (جدول 1301، متغیر 616، سال ۲۰۱۰). شاهد: `decisions.md` §۸،
  `external` در `config/capstone.default.toml`.
- **۱۲.۲** · انجام‌شده — رایگان و بی‌کلید. شاهد: `docs/evidence/ibge-access-his-attestation.txt`.
- **۱۲.۳** · انجام‌شده — پیوند با مکان سفارش + فرضیه. شاهد: `sql/005_external_signal.sql`، `sql/006_external_bridge.sql`،
  `report.md` §۷.
- **۱۲.۴** · انجام‌شده — schema جدا. شاهد: `capstone.external_municipio` در `sql/005_external_signal.sql`.
- **۱۲.۵** · انجام‌شده — نتیجهٔ منفی گزارش شده. شاهد: `docs/evidence/model-ablation-run.txt` (بازهٔ bootstrapِ delta
  برای مدل انتخاب‌شده صفر را در بر دارد)، `report.md` §۷.
- **۱۲.۶** · انجام‌شده — تست‌های مرحلهٔ ۱ نمی‌شکنند. شاهد: اجرای مجموعهٔ مرحلهٔ ۱ در این دور (گزارش تحویل).

## ۱۳. جزئیات `02` و `03` که این مرحله رویشان تکیه دارد

- **۱۳.۱** · انجام‌شده — روش اندازه‌گیری زمان (چند اجرا، پراکندگی، محیط). شاهد: `scripts/analyze_ceiling_feature.py`،
  فایل‌های `docs/evidence/ceiling-feature-analysis.*.txt`.
- **۱۳.۲** · انجام‌شده — پلن قبل/بعد. شاهد: همان فایل‌ها (قبل و بعد از `ANALYZE`) و
  `docs/evidence/ceiling-feature-analysis.join-once-before.txt` / `…-after.txt`.
- **۱۳.۳** · انجام‌شده — هزینهٔ پنهان index (مرحلهٔ ۲). شاهد: `../stage-2-kiarash-akbari/report.md`.
- **۱۳.۴** · انجام‌شده — کوئری‌ای که index نجاتش نمی‌دهد (مرحلهٔ ۲). شاهد: همان.
- **۱۳.۵** · انجام‌شده — Function داخل `SELECT`. شاهد: `sql/004_as_of_functions.sql`.
- **۱۳.۶** · انجام‌شده — SQLAlchemy/psycopg امن (پارامتری، بدون connection بازمانده). شاهد: `src/capstone/features.py`،
  `src/capstone/errors.py` (رمز در هیچ پیام خطایی نیست).
- **۱۳.۷** · انجام‌شده (در مرحلهٔ ۲؛ مرحلهٔ ۴ با Function) — Procedure پارامتردار و idempotent (`02 §۷`). `04 §معماری` «View یا
  Procedure» می‌گوید و Procedureِ تازه نمی‌خواهد. Procedureها: `olist.refresh_monthly_category_snapshot` و `…_range` در
  `../stage-2-kiarash-akbari/sql/003_functions_and_snapshots.sql` و `004_performance_indexes.sql`، با تستِ idempotency در
  `../stage-2-kiarash-akbari/tests/test_postgres_integration.py`؛ گامِ `load-database` آن‌ها را در دیتابیسِ زنجیره هم می‌سازد (`pg_proc`
  سندباکس، ۲۰۲۶-۱۱-۲۹). چرا مرحلهٔ ۴ Function است (`refresh_external_municipio` تعداد برمی‌گرداند و درونِ تراکنشِ فراخوان می‌ماند؛
  توابعِ as-of در `SELECT` خوانده می‌شوند): `decisions.md` §۴۵.
- **۱۳.۸** · انجام‌شده — مرز نشت‌ناپذیر آموزش/ارزیابی. شاهد: `capstone.system.time_split`، `tests/test_capstone_system.py`.
- **۱۳.۹** · انجام‌شده (با فرضِ صریح) — معیار هزینه‌محور (`03 §۶`). `04` قیمتی نمی‌دهد و تصمیم را با سهمیه می‌گیرد؛ پس هزینه
  به ازای ۱۰۰۰ سفارش با دو قیمتِ نمادین گزارش شد: تماس × `C_contact` + ازدست‌رفته × `C_miss`. در ۱۰٪: ۱۰۰ تماس، ۲۴٫۱ شکار، ۸۳٫۹
  ازدست‌رفته؛ قاعده ۲۳٫۲ / ۸۴٫۸؛ صرفه‌جوییِ مدل ۰٫۸ `C_miss` با بازهٔ [-0.5, 2.3] (ثابت نشده). شاهد: `scripts/cost_per_thousand.py`،
  `docs/evidence/cost-per-1000.txt` (از `docs/evidence/model-run.json`)، `decisions.md` §۴۴، `report.md` §۳؛ تست: `tests/test_cost_per_thousand.py`.
- **۱۳.۱۰** · انجام‌شده — ارزیابی چندتکه با پراکندگی. شاهد: پراکندگی ماهانه و بازهٔ bootstrap
  (`model_vs_rule_recall_delta_ci95`) در `docs/evidence/model-run.json`.
- **۱۳.۱۱** · انجام‌شده (ماشین دانشجو + سندباکس) — Model Card و انصاف بین زیرگروه‌ها (`03 §۸`). شاهد: `docs/model_card.md` (کاربرد، داده، معیارها،
  محدودیت‌ها، جمعیتِ نامناسب، «کجا می‌شکند»، پاراگراف انصاف)؛ تفکیکِ `customer_state` با `scripts/fairness_by_state.py`
  روی امتیازهای ذخیره‌شدهٔ دورهٔ ارزیابی، یک سهمیهٔ سراسری: `docs/evidence/fairness-by-state.txt` (`.json`)، اجراشده روی ThinkPadِ دانشجو
  (۲۰۲۶-۱۱-۲۹، PostgreSQL 16.15، `run-20261129T165500Z` از زنجیرهٔ `docs/evidence/chain-run-log.rash-ThinkPad-L14-Gen-1-2026-11-29-integrated.txt`)
  که ۴۵۴ از ۱٬۸۸۷ و recall 0.22287677957781052 (بازهٔ ۹۵٪ [0.2053, 0.2415]) را بازتولید کرد؛ ۱۱ ایالت تفسیرپذیر (≥ ۳۰ منفی)، ۱۶ ایالت
  «تفسیرناپذیر»؛ SP recall ۰٫۱۵۱ [0.130, 0.176] در برابر RJ ۰٫۳۷۸ [0.322, 0.437]. زنجیرهٔ تازهٔ سندباکس (`run-20261129T175350Z`،
  `docs/evidence/chain-run-log.sandbox-2026-11-29.txt`) همین جدول را رقم به رقم داده بود. تست: `tests/test_fairness_by_state.py`.
- **۱۳.۱۲** · انجام‌شده — همان کد اعتبارسنجی در مسیر پیش‌بینی. شاهد: `src/capstone/predict.py` (loader مرحلهٔ ۱ و همان Viewها).

## ۱۴. آنچه فقط دانشجو تعیین می‌کند

- **۱۴.۱** · نامشخص — موعد تحویل واقعی.
- **۱۴.۲** · نامشخص — آیا سقف ۴۵ دقیقه دانلودِ داده را هم می‌خورد. اجرای سندباکس دانلود را نمی‌شمارد (CSVها از پیش روی دیسک بودند).
- **۱۴.۳** · انجام‌شده — D1/D2/D3 و مرز. شاهد: `config/capstone.default.toml`، `decisions.md` §۱–۴.
- **۱۴.۴** · انجام‌شده — منبع API و فرضیه. شاهد: بند ۱۲.۱.

## آنچه هنوز باید روی ماشین دانشجو انجام شود

1. چرخاندن رمز دیتابیسی که پیش‌تر در یک خروجی تست دیده شد، پیش از هر اجرا.
2. ~~اجرای `scripts/run_chain.py` روی دیتابیسِ تازه و ذخیرهٔ manifest.~~ انجام شد (۲۰۲۶-۱۱-۲۸): `docs/evidence/chain-run-manifest.rash-ThinkPad-L14-Gen-1-2026-11-28.json`.
3. ~~`scripts/analyze_ceiling_feature.py --tag <نام>` روی دیتابیسِ بی‌کار.~~ انجام شد: `docs/evidence/ceiling-feature-analysis.rash-ThinkPad-L14-Gen-1-2026-11-28.txt`؛
   بعد با ۳۰ تکرار روی شاخهٔ ترکیبی دوباره سنجیده شد (۲۰۲۶-۱۱-۲۹، `docs/evidence/ceiling-feature-analysis.thinkpad-2026-11-29-ac.txt` و `…-int.txt`)؛
   نتیجه در بند ۵.۳. حاشیه کم است؛ برای حاشیهٔ پایدار کوئری باید سبک‌تر شود.
4. ساختن دوبارهٔ هر دو نوتبوک و اجرای تست‌ها: نوتبوک‌ها و تست‌ها با دیتابیس انجام شد (`Ran 595 tests`، `OK (skipped=16)`،
   `docs/evidence/chain-run-log.rash-ThinkPad-L14-Gen-1-2026-11-28.txt`؛ نوتبوک‌ها در commitِ `0943702`). بی‌دیتابیس و smoke/سرتاسری روی دیتابیسِ دورریختنی در آن جلسه ثبت نشد؛
   روی ThinkPad در ۲۰۲۶-۱۱-۲۹ انجام شد (بند ۵ پایین).
5. ~~`scripts/fairness_by_state.py --machine <نام ماشین>` بعد از یک زنجیرهٔ تازه روی ThinkPad (بند ۱۳.۱۱).~~ انجام شد (ThinkPadِ دانشجو،
   ۲۰۲۶-۱۱-۲۹، `run-20261129T165500Z`): `docs/evidence/fairness-by-state.txt`؛ با جدولِ سندباکس یکسان. در همان جلسه مجموعهٔ بی‌دیتابیس
   `Ran 615`، `OK (skipped=18)` و smoke/سرتاسری روی دیتابیسِ دورریختنی `Ran 14`، `OK` بدون skip.
