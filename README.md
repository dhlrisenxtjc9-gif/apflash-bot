# بوت Asees (نسخة Python 3)

تم تحويل جميع ملفات المشروع من PHP إلى Python 3 دون تغيير النصوص أو الأزرار أو المنطق أو هيكل ملفات التخزين (`stor/*.json`, `data/*.json`, `mem/members.txt`, `stat.txt`, `ban.txt`).

## مطابقة الملفات
- `control.php` → `control.py`
- `admin.php` → `admin.py`
- `user-section.php` → `user_section.py`
- `login.php` → `login.py`
- `wak.php` → `wak.py`
- ملفات التشغيل والاستضافة: `app.py`, `wsgi.py`, `requirements.txt`, `Procfile`

## تثبيت المكتبات
```bash
pip install -r requirements.txt
```

## طرق التشغيل على جميع الاستضافات
1. **استضافات Webhook (Render / Railway / Heroku / Fly.io):**
   - أمر البدء: `gunicorn app:app` (مجهز في `Procfile`).
   - بعد الرفع، افتح الرابط التالي مرة واحدة لتفعيل الويب هوك:
     `https://YOUR_DOMAIN/set_webhook?url=https://YOUR_DOMAIN/`
2. **استضافات WSGI (PythonAnywhere / cPanel Python App):**
   - اختر الملف `wsgi.py` وكائن التطبيق `application`.
3. **استضافات البوتات أو VPS (Polling بدون دومين):**
   ```bash
   python3 app.py --polling
   ```
   أو عيّن متغير البيئة `RUN_MODE=polling`.

## متغيرات البيئة الاختيارية
يمكنك وضع القيم عبر متغيرات البيئة في الاستضافة أو تعديلها مباشرة داخل `control.py`:
- `BOT_TOKEN`
- `ADMIN_ID`
- `API_KEY_5SIM`
- `API_KEY_SMS_MAN`
- `API_KEY_SUPER`
- `API_KEY_VAK`
- `API_KEY_SMS`
