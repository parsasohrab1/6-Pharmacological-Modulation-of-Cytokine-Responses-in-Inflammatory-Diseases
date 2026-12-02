# PharmaCytoSim

ثبت پیش‌نگر «طرح تعدیل دارویی»: نویسنده دارو، گره سیتوکینی، خوانش و جهت را قفل می‌کند؛ سامانه همان متن را روی شبکه نسخه‌دار شبیه‌سازی می‌کند. هش ثبت، نمره را در بر ندارد.

این نسخه بلوغ فناوری ۵ است. پنج ماژول به هم وصل‌اند و در محیط داده‌ای مرتبط سنجیده شده‌اند: سازوکارهای ChEMBL، شناسه‌های DrugBank و KEGG از جعبه‌اطلاعات ویکی‌پدیا وقتی با همان ChEMBL همخوان باشند، CID پاب‌کم به‌عنوان کلید شیمیایی STITCH، و لنگرهای Europe PMC. توضیح در [TRL5_VALIDATION.md](TRL5_VALIDATION.md).

## اجرا

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --port 8096
```

```bash
cd frontend
npm install
npm run dev -- -p 3006
```

کلید آزمایشگاهی: `pcs_demo_dev`.

```bash
python scripts/validate_trl5.py
cd backend && python -m pytest
```

بدون Docker، پایگاه SQLite و گراف حافظه‌ای کافی است. `docker compose up` پستگرس، Redis، Neo4j و صف Celery را وصل می‌کند. مسیر اعتبارسنجی‌شده همین حالت inline است.

## پنج ماژول

1. نگاشت دارو به هدف و به گره سیتوکینی.
2. نان اشغال خطی برای خوانش سیگنال یا سطح لیگاند.
3. ثبت پیش‌نگر با شناسه `PCS`، نسخه و قفل.
4. امتیاز SI-6 برای کامل‌بودن طرح، جدا از موافقت شبکه.
5. پرچم خارج از هدف و خطرهای کلاسی برچسب‌دار.

سامانه دستگاه پزشکی نیست و دوز پیشنهاد نمی‌کند.

## داده

داده جاگذاری‌شده در `data/snapshot/` است. بازیابی خام در `scripts/fetch_*.py` و `scripts/build_snapshot.py` است. ChEMBL تحت CC BY-SA 3.0 از EMBL-EBI است.
