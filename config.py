# ملف الإعدادات السرية والمخفية — محمي من العرض داخل البوت
# ملاحظة: لا يتم عرض أي رابط موقع أو مفتاح API للمستخدمين أو داخل أزرار/رسائل البوت إطلاقاً.

# ==================== إعدادات البوت الأساسية ====================
BOT_CONFIG = {
    "token": "9203662009:AAFGqkUQMWSuXYoi5YvmFcWDhGaNaNtDvI4",
    "bot_username": "dark_qqp_bot",
    "dev_username": "dsjnk1001",
    "api_id": 1724716,
    "api_hash": "00b2d8f59c12c1b9a4bc63b70b461b2f",
    "admin_id": 1302618546,
    "admin_id_2": 8304874598,
    "new_password": "Visco",  # كلمة مرور التحقق بخطوتين للحسابات التي يتم استلامها
}

# ==================== إعدادات مصدر الأرقام المخفي (Server-Side Only) ====================
# يعمل مع أي موقع يدعم بروتوكول Handler API القياسي (getBalance, getPrices, getNumber, getStatus, setStatus)
# يبقى الرابط والمفتاح مخفيين بالكامل داخل هذا الملف (أو قاعدة البيانات عند إدخالهما من داخل البوت).
SMS_PROVIDER_CONFIG = {
    "enabled": True,
    "base_url": "https://api.sms-activate.org/stubs/handler_api.php",
    "api_key": "",  # يمكنك وضعه هنا أو إدخاله مباشرة من داخل لوحة الأدمن في البوت
    "timeout": 20,  # مهلة الاتصال بالثواني
    "cache_ttl": 180,  # مدة حفظ الأسعار والتوفر مؤقتاً (ثانية)
    "usd_rate_from_provider": 0.011,  # معامل التحويل إلى الدولار (1.0 للدولار أو 0.011 للروبل)
    "profit_margin_percent": 25,  # نسبة الربح المئوية المضافة فوق سعر المصدر
    "profit_fixed_usd": 0.15,  # أقل ربح ثابت مضاف بالدولار
    "fallback_catalog_enabled": True,  # إبقاء الخدمات والمتطلبات ظاهرة عند أي دولة
}
