# حقوق المطور: الـمـطـور زيڪو الأسـطـورة♕•™
"""بوت الأرقام والحسابات المتكامل — نسخة Python 3 الكاملة."""

import html
import math
import os
import random
import re
import time
import zipfile
from datetime import datetime

from config import BOT_CONFIG
from plugins.countries import get_all_countries_list
from plugins.get_code import (
    change_password,
    count_ses,
    enable_password,
    get_code,
    mtproto_complete_login,
    mtproto_send_code,
)
from plugins.messages import MSGS
from plugins.services import get_service_by_code
from plugins.sms_provider import (
    provider_cfg,
    provider_clear_cache,
    provider_get_balance,
    provider_get_number,
    provider_get_service_offers,
    provider_get_status,
    provider_is_configured,
    provider_mask_key,
    provider_request_resend,
    provider_set_status,
)
from set_module import BASE_DIR, DB_DIR, SESSIONS_DIR, JsonDB, tg_api

# ==================== الإعدادات الأساسية ====================
API_ID = BOT_CONFIG["api_id"]
API_HASH = BOT_CONFIG["api_hash"]
ADMIN_ID = int(BOT_CONFIG["admin_id"])
ADMIN_ID_2 = int(BOT_CONFIG["admin_id_2"])
NEW_PASSWORD = BOT_CONFIG["new_password"]
TOKEN = BOT_CONFIG["token"]
BOT_USERNAME = BOT_CONFIG["bot_username"]
DEV_USERNAME = BOT_CONFIG["dev_username"]

# ==================== تهيئة قاعدة البيانات ====================
db = JsonDB(os.path.join(DB_DIR, "KingA.json"))

if not db.exists("accounts"):
    db.set("accounts", [])
if not db.exists("countries") or not db.get("countries", []):
    db.set("countries", get_all_countries_list())
if not db.exists("bad_guys"):
    db.set("bad_guys", [])
if not db.exists("force"):
    db.set("force", [])
if not db.exists("processed_payments"):
    db.set("processed_payments", [])
if not db.exists("admins"):
    db.set("admins", [ADMIN_ID, ADMIN_ID_2])
else:
    cur_admins = [int(x) for x in db.get("admins", [])]
    changed = False
    for aid in (ADMIN_ID, ADMIN_ID_2):
        if aid not in cur_admins:
            cur_admins.append(aid)
            changed = True
    if changed:
        db.set("admins", cur_admins)
if not db.exists("payment_settings"):
    db.set(
        "payment_settings",
        {
            "stars_per_usd": 50,
            "binance_id": "لم يتم تعيين معرف بينانس بعد",
        },
    )


# ==================== دوال مساعدة ====================
def bot_send(method: str, params: dict = None, file_field: tuple = None) -> dict:
    return tg_api(TOKEN, method, params or {}, file_field=file_field)


def send_msg(chat_id, text: str, buttons: list = None, parse_mode: str = "HTML") -> dict:
    params = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True,
    }
    if buttons is not None:
        params["reply_markup"] = {"inline_keyboard": buttons}
    return bot_send("sendMessage", params)


def edit_msg(chat_id, message_id, text: str, buttons: list = None, parse_mode: str = "HTML") -> dict:
    params = {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True,
    }
    if buttons is not None:
        params["reply_markup"] = {"inline_keyboard": buttons}
    return bot_send("editMessageText", params)


def answer_cb(cb_id: str, text: str = "", alert: bool = False) -> dict:
    return bot_send(
        "answerCallbackQuery",
        {"callback_query_id": cb_id, "text": text, "show_alert": alert},
    )


def is_numeric_val(text: str) -> bool:
    try:
        float(text)
        return True
    except Exception:
        return False


def is_admin_user(user_id) -> bool:
    uid = int(user_id)
    admins = [int(x) for x in db.get("admins", [ADMIN_ID, ADMIN_ID_2])]
    return uid == ADMIN_ID or uid == ADMIN_ID_2 or uid in admins


def find_country_by_code(calling_code: str):
    for c in db.get("countries", []):
        if str(c.get("calling_code")) == str(calling_code):
            return c
    return None


def find_country_by_phone(phone_full: str):
    best_match = None
    best_len = 0
    for c in db.get("countries", []):
        cc_clean = str(c.get("calling_code", "")).rstrip("CK")
        if cc_clean and phone_full.startswith(cc_clean) and len(cc_clean) > best_len:
            best_match = c
            best_len = len(cc_clean)
    return best_match


def get_user_balance(user_id) -> float:
    u = db.get(f"user_{user_id}", {"coins": 0, "id": int(user_id)})
    return round(float(u.get("coins", 0)), 4)


def adjust_user_balance(user_id, delta: float) -> float:
    u = db.get(f"user_{user_id}", {"coins": 0, "id": int(user_id)})
    new_bal = max(0.0, round(float(u.get("coins", 0)) + float(delta), 4))
    u["coins"] = new_bal
    u["id"] = int(user_id)
    db.set(f"user_{user_id}", u)
    return new_bal


def notify_admins(text: str, buttons: list = None) -> None:
    admins = sorted(set([ADMIN_ID, ADMIN_ID_2] + [int(x) for x in db.get("admins", [])]))
    for aid in admins:
        if aid > 0:
            send_msg(aid, text, buttons)


def save_order(order: dict) -> None:
    db.set(f"order_{order['id']}", order)


def get_order(order_id: str):
    o = db.get(f"order_{order_id}", None)
    return o if isinstance(o, dict) else None


def get_user_orders(user_id, limit: int = 10) -> list:
    items = []
    for k in db.keys("order_%"):
        o = db.get(k[0], None)
        if isinstance(o, dict) and str(o.get("user_id", "")) == str(user_id):
            items.append(o)
    items.sort(key=lambda x: int(x.get("created_at", 0)), reverse=True)
    return items[:limit]


def build_countries_keyboard(
    countries: list,
    item_prefix: str,
    nav_action: str,
    back_cb: str,
    page: int = 0,
    flt: str = "all",
    price_field: str = "price",
) -> list:
    filtered = []
    for c in countries:
        reg = c.get("region", "foreign")
        if flt == "arab" and reg != "arab":
            continue
        if flt == "foreign" and reg != "foreign":
            continue
        filtered.append(c)

    per_page = 20
    total = len(filtered)
    total_pages = max(1, math.ceil(total / per_page))
    page = max(0, min(page, total_pages - 1))
    sliced = filtered[page * per_page : (page + 1) * per_page]

    buttons = [
        [
            {"text": ("✅ " if flt == "all" else "") + "🌍 الكل", "callback_data": f"pg:{nav_action}:all:0"},
            {"text": ("✅ " if flt == "arab" else "") + "🌙 العربية", "callback_data": f"pg:{nav_action}:arab:0"},
            {"text": ("✅ " if flt == "foreign" else "") + "🌐 الأجنبية", "callback_data": f"pg:{nav_action}:foreign:0"},
        ]
    ]

    row = []
    for c in sliced:
        cc = c["calling_code"]
        nm = c["name"]
        pr = c.get(price_field, c.get("price", "0"))
        btn = {"text": f"{nm} : {pr} $", "callback_data": f"{item_prefix}:{cc}"}
        if len(row) < 2:
            row.append(btn)
        else:
            buttons.append(row)
            row = [btn]
    if row:
        buttons.append(row)

    if total_pages > 1:
        nav_row = []
        if page > 0:
            nav_row.append({"text": "السابق ➡️", "callback_data": f"pg:{nav_action}:{flt}:{page - 1}"})
        nav_row.append({"text": f"📄 {page + 1}/{total_pages}", "callback_data": "noop"})
        if page < total_pages - 1:
            nav_row.append({"text": "⬅️ التالي", "callback_data": f"pg:{nav_action}:{flt}:{page + 1}"})
        buttons.append(nav_row)

    buttons.append([{"text": "رجوع ↩️", "callback_data": back_cb}])
    return buttons


def build_country_services_view(cc: str, user_id):
    country = find_country_by_code(cc)
    if country is None:
        return None
    local_tg = db.get(f"accounts_{cc}", [])
    if not isinstance(local_tg, list):
        local_tg = []
    offers = provider_get_service_offers(cc, country, local_tg, db=db)
    balance = get_user_balance(user_id)

    total_instant = 0
    buttons = []
    row = []
    for code, offer in offers.items():
        total_instant += int(offer["count"])
        badge = f" ({offer['count']})" if offer["count"] > 0 else " •"
        btn = {
            "text": f"{offer['emoji']} {offer['name']} | {offer['price']}${badge}",
            "callback_data": f"svc:{cc}:{code}",
        }
        if len(row) < 2:
            row.append(btn)
        else:
            buttons.append(row)
            row = [btn]
    if row:
        buttons.append(row)

    buttons.append([
        {"text": "🔄 تحديث الأسعار", "callback_data": f"countries:{cc}"},
        {"text": "رجوع للدول ↩️", "callback_data": "buy"},
    ])
    avail_label = f"{total_instant} رقم" if total_instant > 0 else "متاح عبر الطلب الفوري"
    text = MSGS["COUNTRY_SERVICES_HEADER"] % (country["name"], cc, balance, avail_label)
    return {"text": text, "buttons": buttons}


def check_force_sub(user_id):
    for channel in db.get("force", []):
        ch = "@" + str(channel).lstrip("@")
        res = bot_send("getChatMember", {"chat_id": ch, "user_id": user_id})
        status = res.get("result", {}).get("status", "")
        if status not in ("creator", "administrator", "member", "restricted"):
            return str(channel).lstrip("@")
    return None


def get_user_buttons() -> list:
    return [
        [
            {"text": "- شراء رقم ✅ .", "callback_data": "buy"},
            {"text": "💳 شحن رصيد ⭐.", "callback_data": "deposit"},
        ],
        [
            {"text": "📩 طلب كود", "callback_data": "req_code_menu"},
            {"text": "📋 طلباتي وأرقامي", "callback_data": "my_orders"},
        ],
        [
            {"text": "- بيع حساب 🚀.", "callback_data": "sell"},
            {"text": "- تحويل رصيد ♻️.", "callback_data": "transfer"},
        ],
        [
            {"text": "- سحب رصيد 💰.", "callback_data": "ssart"},
            {"text": "- الدعم 👨‍✈️.", "callback_data": "supper"},
        ],
        [
            {"text": "- القوانين 🔐.", "callback_data": "liscgh"},
            {"text": "👨‍💻 مراسلة المطور", "url": f"https://t.me/{DEV_USERNAME}"},
        ],
    ]


def get_admin_keyboard() -> list:
    return [
        [
            {"text": "- اعدادات الارقام 🚀 .", "callback_data": "ajxjao"},
            {"text": "⚙️ إدارة المصدر (مخفي)", "callback_data": "provider_panel"},
        ],
        [
            {"text": "- الاشتراك الاجباري 〽️.", "callback_data": "ajxkho"},
            {"text": "- قسم الادمنيه 👨‍✈️.", "callback_data": "aksgl"},
        ],
        [
            {"text": "- قسم البيع و الشراء 💰 .", "callback_data": "ajkofgl"},
            {"text": "💳 اعدادات الدفع ⭐.", "callback_data": "payment_settings"},
        ],
        [
            {"text": "- قسم الرصيد 🤍.", "callback_data": "ajkcoingl"},
            {"text": "- قسم الحظر 🚫.", "callback_data": "bbvjls"},
        ],
        [
            {"text": "- قناة اثباتات التسليم 🖤 .", "callback_data": "set_trust_channel"},
            {"text": "- تعديل رسالة القوانين 🔐 .", "callback_data": "edit_rules"},
        ],
        [
            {"text": "📢 قسم الإذاعة", "callback_data": "broadcast"},
            {"text": "📊 إحصائيات البوت", "callback_data": "bot_stats"},
        ],
        [
            {"text": "📦 نسخة احتياطية (Backup)", "callback_data": "zip_all"},
        ],
    ]


def set_state(user_id, step: str, data: dict = None) -> None:
    db.set(f"state_{user_id}", {"step": step, "data": data or {}})


def get_state(user_id):
    return db.get(f"state_{user_id}", None)


def clear_state(user_id) -> None:
    db.delete(f"state_{user_id}")


def publish_trust_message(country_name: str, service_name: str, phone_number: str, price, user_id, code: str) -> None:
    trust_ch = db.get("trust_channel", "")
    if not trust_ch:
        return
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    trust_msg = MSGS["TRUST_MESSAGE"] % (
        country_name,
        service_name,
        str(phone_number)[:8],
        price,
        str(user_id)[:8],
        code,
        current_time,
    )
    send_msg(
        "@" + str(trust_ch).lstrip("@"),
        trust_msg,
        [[{"text": "شراء رقم فوري 🚀", "url": f"https://t.me/{BOT_USERNAME}"}]],
    )


def handle_message(msg: dict) -> None:
    if msg.get("chat", {}).get("type", "") != "private":
        return

    user_id = msg["chat"]["id"]
    text = (msg.get("text") or "").strip()
    first_name = html.escape(msg.get("from", {}).get("first_name", "مستخدم"))
    uname_raw = msg.get("from", {}).get("username")
    username = f"@{uname_raw}" if uname_raw else "None"

    bans = [str(x) for x in db.get("bad_guys", [])]
    if str(user_id) in bans:
        return

    # معالجة الدفع الناجح عبر نجوم تليجرام
    if "successful_payment" in msg:
        sp = msg["successful_payment"]
        payload = sp.get("invoice_payload", "")
        charge = sp.get("telegram_payment_charge_id", payload)
        done = db.get("processed_payments", [])
        if charge not in done:
            parts = payload.split("_")
            if parts and parts[0] == "stars" and len(parts) >= 4:
                pay_uid = parts[1]
                usd_amt = round(float(parts[2]), 4)
                stars = int(parts[3])
                if usd_amt > 0:
                    new_bal = adjust_user_balance(pay_uid, usd_amt)
                    done.append(charge)
                    db.set("processed_payments", done)
                    send_msg(
                        pay_uid,
                        f"✅ <b>تم شحن رصيدك بنجاح عبر نجوم تليجرام ⭐!</b>\n\n"
                        f"💰 المبلغ المضاف : <b>{usd_amt} $</b> ({stars} ⭐)\n"
                        f"💳 رصيدك الحالي : <b>{new_bal} $</b>",
                    )
                    notify_admins(
                        f"⭐ <b>عملية شحن جديدة عبر نجوم تليجرام</b>\n\n"
                        f"🆔 المستخدم : <code>{pay_uid}</code>\n"
                        f"👤 المعرف : {username}\n"
                        f"⭐ النجوم : {stars}\n"
                        f"💰 الرصيد المضاف : {usd_amt} $"
                    )
        return

    if text == "/sell_price":
        countries = db.get("countries", [])
        out = "\n".join(f"{i['name']} ({i['calling_code']}): {i['sell_price']}$" for i in countries)
        send_msg(user_id, out if out else "- لا توجد دول مضافة حالياً.")
        return

    if text in ("/start", "/cancel"):
        clear_state(user_id)
        missing_ch = check_force_sub(user_id)
        if missing_ch is not None:
            sub_msg = (
                "<b>⚠️︙عذراً عزيزي يجب عليك الاشتراك بقناة البوت</b>\n"
                "🚀︙القناة يتم بها نشر تحديثات البوت\n"
                f"✨︙رابط القناة : @{missing_ch}\n\n"
                "• اشترك في القناة ثم أرسل : /start"
            )
            send_msg(
                user_id,
                sub_msg,
                [
                    [{"text": "📢 اشترك في القناة", "url": f"https://t.me/{missing_ch}"}],
                    [{"text": "🔄 تحقق من الاشتراك", "callback_data": "main"}],
                ],
            )
            return

        keyboard = get_admin_keyboard()
        buttons = get_user_buttons()
        if not db.exists(f"user_{user_id}"):
            db.set(f"user_{user_id}", {"coins": 0, "id": int(user_id)})
            if is_admin_user(user_id):
                send_msg(user_id, MSGS["ADMIN_MESSAGE"], keyboard)
            send_msg(user_id, MSGS["START_MESSAGE"] % (user_id, 0), buttons)
            members = len(db.keys("user_%"))
            send_msg(
                ADMIN_ID,
                f"• دخل شخص جديد الي البوت الخاص بك 👾\n\n"
                f"- معلومات المستخدم الجديد .\n\n"
                f"- اسمه : <a href=\"tg://user?id={user_id}\">{first_name}</a>\n"
                f"- معرفه : {username}\n"
                f"- ايديه : {user_id}\n\n"
                f"• اجمالي الاعضاء : {members}",
            )
        else:
            coins = get_user_balance(user_id)
            if is_admin_user(user_id):
                send_msg(user_id, MSGS["ADMIN_MESSAGE"], keyboard)
            send_msg(user_id, MSGS["START_MESSAGE"] % (user_id, coins), buttons)
        return

    state = get_state(user_id)
    if state is None:
        return

    step = state.get("step", "")
    sdata = state.get("data", {})

    admin_steps = {
        "reply_to_user", "edit_rules_msg", "chg_sell_price", "chg_buy_price",
        "add_force_ch", "del_force_ch", "set_trust_ch", "add_coins_uid",
        "add_coins_amt", "del_coins_uid", "del_coins_amt", "ban_uid",
        "unban_uid", "rig_phone", "rig_otp", "rig_2fa", "add_country_name",
        "add_country_code", "add_country_price", "add_country_sell_price",
        "add_admin_uid", "del_admin_uid", "set_stars_rate", "set_binance_id",
        "broadcast_msg", "set_provider_margin", "set_provider_api_key",
        "set_provider_base_url", "set_provider_rate",
    }
    if step in admin_steps and not is_admin_user(user_id):
        clear_state(user_id)
        return

    if step == "reply_to_user":
        target_uid = sdata["target_uid"]
        clear_state(user_id)
        send_msg(target_uid, "رسالة من الدعم:\n" + html.escape(text))
        send_msg(user_id, "تم إرسال الرسالة للعضو بنجاح.")

    elif step == "withdraw_wallet":
        set_state(user_id, "withdraw_amount", {"cash_info": text})
        send_msg(user_id, "- أدخل الكمية التي تريد سحبها.")

    elif step == "withdraw_amount":
        clear_state(user_id)
        if not is_numeric_val(text) or float(text) <= 0:
            send_msg(user_id, "- يجب إدخال رقم صحيح موجب لكمية الرصيد.")
            return
        amount = round(float(text), 4)
        bal = get_user_balance(user_id)
        if amount > bal:
            send_msg(user_id, "- لا يمكنك سحب أكثر مما لديك من الرصيد.")
            return
        adjust_user_balance(user_id, -amount)
        cash_info = html.escape(sdata.get("cash_info", ""))
        notify_admins(
            f"• طلب سحب رصيد من عضو:\n\n- ايديه: <code>{user_id}</code>\n- يوزره: {username}\n- المحفظة: {cash_info}\n- مبلغ السحب: <b>{amount} $</b>",
            [[{"text": "✅︙تأكيد عملية التحويل .", "callback_data": f"confirm_withdraw_{user_id}"}]],
        )
        send_msg(user_id, f"- تم تقديم طلب سحب {amount}$ من رصيدك بنجاح.")

    elif step == "support_message":
        clear_state(user_id)
        safe_text = html.escape(text)
        notify_admins(
            f"رسالة جديدة من الدعم:\n\n- اسم المستخدم: <a href='tg://user?id={user_id}'>{first_name}</a>\n- معرف المستخدم: {username}\n- ايدي المستخدم: <code>{user_id}</code>\n\nالرسالة: {safe_text}",
            [[{"text": "الرد على العضو", "callback_data": f"reply_{user_id}"}]],
        )
        send_msg(user_id, "تم إرسال رسالتك إلى الدعم، سيتم الرد عليك في أقرب وقت ممكن.")

    elif step == "edit_rules_msg":
        clear_state(user_id)
        db.set("rules_message", text)
        send_msg(user_id, "تم تحديث رسالة القوانين بنجاح.", [[{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "admin_panel"}]])

    elif step == "chg_sell_price":
        clear_state(user_id)
        if not is_numeric_val(text) or float(text) < 0:
            send_msg(user_id, "- برجاء إرسال رقم صحيح أو عشري موجب.")
            return
        price = round(float(text), 2)
        countries = db.get("countries", [])
        updated = False
        for c in countries:
            if str(c["calling_code"]) == str(sdata["calling_code"]):
                c["sell_price"] = price
                updated = True
                break
        if updated:
            db.set("countries", countries)
            send_msg(user_id, f"- تم تغيير سعر بيع دولة {sdata['name']} إلى {price} $")
        else:
            send_msg(user_id, "- حدث خطأ أثناء تغيير سعر الخدمة ❌")

    elif step == "chg_buy_price":
        clear_state(user_id)
        if not is_numeric_val(text) or float(text) < 0:
            send_msg(user_id, "- برجاء إرسال رقم صحيح أو عشري موجب.")
            return
        price = round(float(text), 2)
        countries = db.get("countries", [])
        updated = False
        for c in countries:
            if str(c["calling_code"]) == str(sdata["calling_code"]):
                c["price"] = price
                updated = True
                break
        if updated:
            db.set("countries", countries)
            send_msg(user_id, f"- تم تغيير سعر شراء دولة {sdata['name']} إلى {price} $")
        else:
            send_msg(user_id, "- حدث خطأ أثناء تغيير سعر الخدمة ❌")

    elif step == "set_provider_api_key":
        clear_state(user_id)
        new_key = text.strip()
        if len(new_key) < 6 or " " in new_key:
            send_msg(user_id, "❌ مفتاح API غير صالح، يرجى إرساله بشكل صحيح بدون مسافات.", [[{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "provider_panel"}]])
            return
        if msg.get("message_id"):
            bot_send("deleteMessage", {"chat_id": user_id, "message_id": msg["message_id"]})
        rt = db.get("provider_runtime", {})
        rt["api_key"] = new_key
        rt["enabled"] = True
        db.set("provider_runtime", rt)
        provider_clear_cache()
        masked = provider_mask_key(new_key)
        bal_check = provider_get_balance(db=db)
        bal_line = (
            f"\n💰 الرصيد المتوفر في المصدر : <b>{bal_check['balance']}</b>"
            if bal_check["ok"]
            else f"\n⚠️ ملاحظة : {bal_check['error']}"
        )
        send_msg(
            user_id,
            f"✅ <b>تم حفظ وتفعيل مفتاح API بنجاح داخل البوت!</b>\n🔑 المفتاح : <code>{masked}</code>{bal_line}",
            [[{"text": "⦉ رجوع لإدارة المصدر ⬅️ ⦊", "callback_data": "provider_panel"}]],
        )

    elif step == "set_provider_base_url":
        clear_state(user_id)
        new_url = text.strip()
        if not re.match(r"^https?://", new_url, re.I):
            send_msg(user_id, "❌ يرجى إرسال رابط صحيح يبدأ بـ https://", [[{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "provider_panel"}]])
            return
        if msg.get("message_id"):
            bot_send("deleteMessage", {"chat_id": user_id, "message_id": msg["message_id"]})
        rt = db.get("provider_runtime", {})
        rt["base_url"] = new_url
        db.set("provider_runtime", rt)
        provider_clear_cache()
        send_msg(
            user_id,
            "✅ <b>تم تحديث رابط المصدر المخفي بنجاح!</b>\n🔒 سيبقى الرابط مخفياً بالكامل عن المستخدمين.",
            [[{"text": "⦉ رجوع لإدارة المصدر ⬅️ ⦊", "callback_data": "provider_panel"}]],
        )

    elif step == "set_provider_rate":
        clear_state(user_id)
        if not is_numeric_val(text) or float(text) <= 0:
            send_msg(user_id, "❌ يرجى إرسال معامل تحويل رقمي موجب (مثال: 1.0 للدولار أو 0.011 للروبل).")
            return
        rt = db.get("provider_runtime", {})
        rt["usd_rate_from_provider"] = float(text)
        db.set("provider_runtime", rt)
        provider_clear_cache()
        send_msg(
            user_id,
            f"✅ تم تحديث معامل التحويل إلى <b>{rt['usd_rate_from_provider']}</b> وتحديث ذاكرة الأسعار.",
            [[{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "provider_panel"}]],
        )

    elif step == "set_provider_margin":
        clear_state(user_id)
        if not is_numeric_val(text) or float(text) < 0 or float(text) > 500:
            send_msg(user_id, "❌ يرجى إرسال نسبة مئوية صحيحة بين 0 و 500 (مثال: 25).")
            return
        rt = db.get("provider_runtime", {})
        rt["profit_margin_percent"] = round(float(text), 2)
        db.set("provider_runtime", rt)
        provider_clear_cache()
        send_msg(
            user_id,
            f"✅ تم تحديث نسبة الربح إلى <b>{rt['profit_margin_percent']}%</b> وتحديث ذاكرة الأسعار.",
            [[{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "provider_panel"}]],
        )

    elif step == "add_force_ch":
        clear_state(user_id)
        ch = text.replace("https://t.me/", "").replace("http://t.me/", "").replace("@", "").replace(" ", "")
        if not ch:
            send_msg(user_id, "- يرجى إرسال معرف قناة صحيح.")
            return
        force = db.get("force", [])
        if ch in force:
            send_msg(user_id, "- هذه القناة ضمن قنوات الاشتراك الإجباري بالفعل.")
            return
        force.append(ch)
        db.set("force", force)
        send_msg(user_id, "- تم حفظ قناة الاشتراك الإجباري بنجاح.")

    elif step == "del_force_ch":
        clear_state(user_id)
        ch = text.replace("https://t.me/", "").replace("http://t.me/", "").replace("@", "").replace(" ", "")
        force = db.get("force", [])
        if ch not in force:
            send_msg(user_id, "- هذه القناة ليست ضمن قنوات الاشتراك الإجباري.")
            return
        force.remove(ch)
        db.set("force", force)
        send_msg(user_id, "- تم حذف قناة الاشتراك الإجباري بنجاح.")

    elif step == "sell_phone":
        clear_state(user_id)
        phone_number = text.replace("+", "").replace(" ", "").replace("-", "")
        if "+" not in text or not phone_number.isdigit():
            send_msg(user_id, "- أرسل رقم الهاتف بشكل صحيح مع + في البداية.")
            return
        matched = find_country_by_phone("+" + phone_number)
        if matched is None:
            send_msg(user_id, "- عذراً، لا يمكنك بيع أرقام لهذه الدولة لأنها غير متاحة في البوت.")
            return
        msg_text = (
            "<b>- معلومات مهمة قبل إتمام عملية البيع ⚠️</b>\n\n"
            f"- الحساب : <code>+{phone_number}</code>\n"
            f"- الدولة : {matched['name']}\n"
            f"- سعر البيع : {matched['sell_price']}$\n\n"
            "<b>- هل تريد متابعة عملية البيع ؟</b>"
        )
        send_msg(
            user_id,
            msg_text,
            [[
                {"text": "إلغاء ❌", "callback_data": "main"},
                {"text": "متابعة ✅", "callback_data": f"next_sell:+{phone_number}"},
            ]],
        )

    elif step == "sell_otp":
        code = text.replace(" ", "")
        session_file = sdata["session_file"]
        phone_number = sdata["phone_number"]
        calling_code = sdata["calling_code"]
        sell_price = sdata["sell_price"]
        pch = sdata.get("phone_code_hash", "")
        res = mtproto_complete_login(session_file, code, None, "+" + phone_number, pch)
        if res["ok"]:
            clear_state(user_id)
            accounts = db.get(f"accounts_{calling_code}", [])
            accounts.append({"phone_number": phone_number, "two-step": NEW_PASSWORD, "session": session_file})
            db.set(f"accounts_{calling_code}", accounts)
            enable_password(session_file, NEW_PASSWORD)
            send_msg(
                user_id,
                f"<b>• تم التحقق من صحة الكود ✅</b>\n\n- الآن الخطوة التالية هي تسجيل الخروج من جميع جلسات الحساب ماعدا جلسة البوت الأساسية، ثم اضغط زر تحقق\n\n<b>- بعد اكتمال التحقق ستحصل على مبلغ قدره {sell_price}$</b> 〽️",
                [[{"text": "تحقق ✅", "callback_data": f"check:{phone_number}:{calling_code}"}]],
            )
        elif res["error"] == "SESSION_PASSWORD_NEEDED":
            set_state(user_id, "sell_2fa", sdata)
            send_msg(user_id, "- أرسل رمز التحقق بخطوتين الخاص بحسابك")
        elif res["error"] == "PHONE_CODE_INVALID":
            clear_state(user_id)
            send_msg(user_id, "❌ رمز التحقق الذي أرسلته غير صحيح.")
        elif res["error"] == "PHONE_CODE_EXPIRED":
            clear_state(user_id)
            send_msg(user_id, "❌ انتهت صلاحية رمز التحقق.")
        else:
            clear_state(user_id)
            send_msg(user_id, "❌ حدث خطأ: " + html.escape(str(res["error"])))

    elif step == "sell_2fa":
        clear_state(user_id)
        session_file = sdata["session_file"]
        phone_number = sdata["phone_number"]
        calling_code = sdata["calling_code"]
        sell_price = sdata["sell_price"]
        res = mtproto_complete_login(session_file, "", text)
        if res["ok"]:
            accounts = db.get(f"accounts_{calling_code}", [])
            accounts.append({"phone_number": phone_number, "two-step": NEW_PASSWORD, "session": session_file})
            db.set(f"accounts_{calling_code}", accounts)
            change_password(session_file, text, NEW_PASSWORD)
            send_msg(
                user_id,
                f"<b>• تم التحقق من صحة الكود ✅</b>\n\n- الآن الخطوة التالية هي تسجيل الخروج من جميع جلسات الحساب ماعدا جلسة البوت الأساسية، ثم اضغط زر تحقق\n\n<b>- بعد اكتمال التحقق ستحصل على مبلغ قدره {sell_price}$</b> 〽️",
                [[{"text": "تحقق ✅", "callback_data": f"check:{phone_number}:{calling_code}"}]],
            )
        else:
            send_msg(user_id, "❌ كلمة المرور غير صحيحة.")

    elif step == "set_trust_ch":
        clear_state(user_id)
        ch = text.replace("https://t.me/", "").replace("http://t.me/", "").replace("@", "").replace(" ", "")
        check = send_msg("@" + ch, "- تم تفعيل قناة إثباتات التسليم بنجاح ✅")
        if not check.get("ok"):
            send_msg(user_id, "- حدث خطأ ❌، تأكد من رفع البوت أدمن في قناتك مع صلاحية إرسال الرسائل.")
        else:
            db.set("trust_channel", ch)
            send_msg(user_id, "- تم تفعيل قناة إثباتات التسليم بنجاح ✅")

    elif step == "transfer_uid":
        if not text.isdigit():
            clear_state(user_id)
            send_msg(user_id, "- أرسل ايدي المستخدم بشكل صحيح.")
            return
        target_id = int(text)
        if target_id == int(user_id):
            clear_state(user_id)
            send_msg(user_id, "- لا يمكنك تحويل الرصيد لنفسك.")
            return
        if not db.exists(f"user_{target_id}"):
            clear_state(user_id)
            send_msg(user_id, "- هذا المستخدم غير موجود ضمن بياناتنا.")
            return
        less = float(db.get("transfer_minimum", 5))
        set_state(user_id, "transfer_amount", {"target_id": target_id, "less": less})
        send_msg(user_id, f"<b>• حسناً قم بإرسال الرصيد الذي تود تحويله ♻</b>\n\n- أدنى حد للتحويل {less} $")

    elif step == "transfer_amount":
        clear_state(user_id)
        if not is_numeric_val(text) or float(text) <= 0:
            send_msg(user_id, "- أرسل الرصيد بشكل صحيح كرقم موجب.")
            return
        raw_amt = round(float(text), 4)
        target_id = sdata["target_id"]
        less = float(sdata["less"])
        fee = round(0.02 * raw_amt, 4)
        total = round(raw_amt + fee, 4)
        bal = get_user_balance(user_id)
        if raw_amt < less:
            send_msg(user_id, f"- الحد الأدنى لتحويل الرصيد هو {less} $.")
            return
        if bal < total:
            send_msg(user_id, f"- رصيد غير كافٍ (المطلوب شامل العمولة: {total} $).")
            return
        adjust_user_balance(user_id, -total)
        adjust_user_balance(target_id, raw_amt)
        send_msg(target_id, f"<b>- تم استلام مبلغ من الرصيد 📥</b>\n\n- قدره : {raw_amt} $\n- من : <code>{user_id}</code>")
        send_msg(user_id, f"<b>- تم إرسال مبلغ من الرصيد 📤</b>\n\n- قدره : {raw_amt} $\n- العمولة : {fee} $\n- إلى : <code>{target_id}</code>")
        notify_admins(f"<b>• تمت عملية تحويل رصيد ♻️</b>\n\n- من : <code>{user_id}</code>\n- إلى : <code>{target_id}</code>\n- المبلغ : {raw_amt}$\n- العمولة : {fee}$")

    elif step == "add_coins_uid":
        if not db.exists(f"user_{text}"):
            clear_state(user_id)
            send_msg(user_id, "- هذا المستخدم لم ينضم إلى البوت بعد.")
            return
        bal = get_user_balance(text)
        set_state(user_id, "add_coins_amt", {"target_uid": text})
        send_msg(user_id, f"- المستخدم : <code>{text}</code>\n- رصيده : {bal} $\n\n- أرسل الآن عدد الرصيد الذي تريد إضافته.")

    elif step == "add_coins_amt":
        clear_state(user_id)
        if not is_numeric_val(text) or float(text) <= 0:
            send_msg(user_id, "- أرسل عدد الرصيد كرقم موجب فقط.")
            return
        amt = round(float(text), 4)
        tuid = sdata["target_uid"]
        new_bal = adjust_user_balance(tuid, amt)
        send_msg(user_id, f"- تم إضافة الرصيد بنجاح ✅\n\n- رصيده الآن : {new_bal} $")
        send_msg(int(tuid), f"- تم إضافة {amt}$ إلى رصيدك ✅\n\n- رصيدك الحالي : {new_bal} $")

    elif step == "del_coins_uid":
        if not db.exists(f"user_{text}"):
            clear_state(user_id)
            send_msg(user_id, "- هذا المستخدم لم ينضم إلى البوت بعد.")
            return
        bal = get_user_balance(text)
        set_state(user_id, "del_coins_amt", {"target_uid": text})
        send_msg(user_id, f"- المستخدم : <code>{text}</code>\n- رصيده : {bal} $\n\n- أرسل الآن عدد الرصيد الذي تريد خصمه.")

    elif step == "del_coins_amt":
        clear_state(user_id)
        if not is_numeric_val(text) or float(text) <= 0:
            send_msg(user_id, "- أرسل عدد الرصيد كرقم موجب فقط.")
            return
        amt = round(float(text), 4)
        tuid = sdata["target_uid"]
        new_bal = adjust_user_balance(tuid, -amt)
        send_msg(user_id, f"- تم خصم الرصيد بنجاح.\n- رصيده الآن : {new_bal} $")

    elif step == "ban_uid":
        clear_state(user_id)
        if not text.isdigit():
            send_msg(user_id, "- أرسل ايدي المستخدم بشكل صحيح.")
            return
        bans = [str(x) for x in db.get("bad_guys", [])]
        if text in bans:
            send_msg(user_id, "- هذا المستخدم محظور من البوت بالفعل.")
            return
        bans.append(text)
        db.set("bad_guys", bans)
        send_msg(user_id, "- تم حظر المستخدم من استخدام البوت.")

    elif step == "unban_uid":
        clear_state(user_id)
        if not text.isdigit():
            send_msg(user_id, "- أرسل ايدي المستخدم بشكل صحيح.")
            return
        bans = [str(x) for x in db.get("bad_guys", [])]
        if text not in bans:
            send_msg(user_id, "- هذا المستخدم غير محظور من البوت.")
            return
        bans.remove(text)
        db.set("bad_guys", bans)
        send_msg(user_id, "- تم رفع حظر المستخدم من استخدام البوت.")

    elif step == "rig_phone":
        phone_number = text.replace("+", "").replace(" ", "").replace("-", "")
        calling_code = sdata["calling_code"]
        name = sdata["name"]
        session_file = os.path.join(SESSIONS_DIR, f"rig_{phone_number}_{int(time.time())}.session")
        res = mtproto_send_code("+" + phone_number, session_file)
        if res["ok"]:
            set_state(
                user_id,
                "rig_otp",
                {
                    "phone_number": phone_number,
                    "calling_code": calling_code,
                    "name": name,
                    "session_file": session_file,
                    "phone_code_hash": res.get("phone_code_hash", ""),
                },
            )
            send_msg(user_id, "- تم إرسال كود التحقق إلى حسابك على تليجرام.\n\n- أرسل الكود بالتنسيق التالي : 1 2 3 4 5")
        else:
            clear_state(user_id)
            if res["error"] == "TELETHON_MISSING":
                send_msg(user_id, "⚠️ يرجى تثبيت مكتبة <code>telethon</code> عبر الأمر: <code>pip install telethon</code>")
            else:
                send_msg(user_id, "❌ خطأ: " + html.escape(str(res["error"])))

    elif step == "rig_otp":
        code = text.replace(" ", "")
        session_file = sdata["session_file"]
        phone_number = sdata["phone_number"]
        calling_code = sdata["calling_code"]
        name = sdata["name"]
        pch = sdata.get("phone_code_hash", "")
        res = mtproto_complete_login(session_file, code, None, "+" + phone_number, pch)
        if res["ok"]:
            clear_state(user_id)
            accounts = db.get(f"accounts_{calling_code}", [])
            accounts.append({"phone_number": phone_number, "two-step": NEW_PASSWORD, "session": session_file})
            db.set(f"accounts_{calling_code}", accounts)
            send_msg(user_id, f"- تم إضافة الحساب إلى قائمة الحسابات لدولة {name}\n- عدد أرقام هذه الدولة : {len(accounts)}\n\n- الرقم جاهز الآن للبيع ✅")
        elif res["error"] == "SESSION_PASSWORD_NEEDED":
            set_state(user_id, "rig_2fa", sdata)
            send_msg(user_id, "- أرسل رمز التحقق بخطوتين الخاص بحسابك")
        else:
            clear_state(user_id)
            send_msg(user_id, "❌ فشل التحقق: " + html.escape(str(res["error"])))

    elif step == "rig_2fa":
        clear_state(user_id)
        session_file = sdata["session_file"]
        phone_number = sdata["phone_number"]
        calling_code = sdata["calling_code"]
        name = sdata["name"]
        res = mtproto_complete_login(session_file, "", text)
        if res["ok"]:
            accounts = db.get(f"accounts_{calling_code}", [])
            accounts.append({"phone_number": phone_number, "two-step": text, "session": session_file})
            db.set(f"accounts_{calling_code}", accounts)
            send_msg(user_id, f"- تم إضافة الحساب إلى قائمة الحسابات لدولة {name}\n- عدد أرقام هذه الدولة : {len(accounts)}\n\n- الرقم جاهز الآن للبيع ✅")
        else:
            send_msg(user_id, "❌ كلمة المرور غير صحيحة.")

    elif step == "add_country_name":
        set_state(user_id, "add_country_code", {"name": text})
        send_msg(user_id, f"- أرسل الآن رمز النداء الخاص بدولة {text} متبوعاً بـ + مثال:\n+20")

    elif step == "add_country_code":
        set_state(user_id, "add_country_price", {"name": sdata["name"], "calling_code": text})
        send_msg(user_id, "- أرسل الآن سعر الرقم لهذه الدولة بعملة الـ $")

    elif step == "add_country_price":
        if not is_numeric_val(text) or float(text) < 0:
            clear_state(user_id)
            send_msg(user_id, "- رجاءً أرسل رقماً صحيحاً، أعد تسجيل الدولة.")
            return
        set_state(
            user_id,
            "add_country_sell_price",
            {"name": sdata["name"], "calling_code": sdata["calling_code"], "price": round(float(text), 2)},
        )
        send_msg(user_id, f"- أرسل الآن سعر بيع الأرقام لدولة {sdata['name']}")

    elif step == "add_country_sell_price":
        clear_state(user_id)
        if not is_numeric_val(text) or float(text) < 0:
            send_msg(user_id, "- رجاءً أرسل سعر بيع رقمياً صحيحاً، أعد تسجيل الدولة.")
            return
        countries = db.get("countries", [])
        countries.append(
            {
                "name": sdata["name"],
                "calling_code": sdata["calling_code"],
                "price": sdata["price"],
                "sell_price": round(float(text), 2),
                "region": "foreign",
            }
        )
        db.set("countries", countries)
        send_msg(user_id, f"- تم حفظ الدولة بنجاح ✅\n- عدد الدول المضافة : {len(countries)}")

    elif step == "add_admin_uid":
        clear_state(user_id)
        if not text.isdigit():
            send_msg(user_id, "- أرسل الايدي أرقاماً فقط.")
            return
        aid = int(text)
        admins = [int(x) for x in db.get("admins", [ADMIN_ID, ADMIN_ID_2])]
        if aid in admins:
            send_msg(user_id, "- العضو أدمن بالفعل ❌")
            return
        admins.append(aid)
        db.set("admins", admins)
        send_msg(user_id, "- تم إضافة العضو أدمن بنجاح ✅")

    elif step == "del_admin_uid":
        clear_state(user_id)
        if not text.isdigit():
            send_msg(user_id, "- أرسل الايدي أرقاماً فقط.")
            return
        aid = int(text)
        if aid in (ADMIN_ID, ADMIN_ID_2):
            send_msg(user_id, "- لا يمكن إزالة المالك الأساسي.")
            return
        admins = [int(x) for x in db.get("admins", [ADMIN_ID, ADMIN_ID_2])]
        if aid not in admins:
            send_msg(user_id, "- العضو ليس أدمن بالبوت ❌")
            return
        admins.remove(aid)
        db.set("admins", admins)
        send_msg(user_id, "- تم إزالة العضو من الأدمن بنجاح ✅")

    elif step == "stars_custom_usd":
        clear_state(user_id)
        if not is_numeric_val(text) or float(text) <= 0:
            send_msg(user_id, "❌ يرجى إرسال رقم صحيح للمبلغ بالدولار (مثال: 5).")
            return
        usd = round(float(text), 2)
        ps = db.get("payment_settings", {"stars_per_usd": 50})
        rate = max(1, int(ps.get("stars_per_usd", 50)))
        stars = int(math.ceil(usd * rate))
        bot_send(
            "sendInvoice",
            {
                "chat_id": user_id,
                "title": f"شحن رصيد بقيمة {usd}$",
                "description": f"شحن رصيد في بوت الأرقام عبر نجوم تليجرام ({stars} ⭐)",
                "payload": f"stars_{user_id}_{usd}_{stars}",
                "provider_token": "",
                "currency": "XTR",
                "prices": [{"label": f"شحن {usd}$", "amount": stars}],
            },
        )

    elif step == "binance_amount":
        if not is_numeric_val(text) or float(text) <= 0:
            clear_state(user_id)
            send_msg(user_id, "❌ يرجى إرسال مبلغ صحيح بالدولار.")
            return
        set_state(user_id, "binance_txid", {"amount": round(float(text), 2)})
        send_msg(user_id, "📎 أرسل الآن رقم العملية (TxID / Order ID) الخاص بالتحويل:")

    elif step == "binance_txid":
        clear_state(user_id)
        amt = sdata["amount"]
        txid = html.escape(text)
        req_id = f"b{int(time.time())}{random.randint(100, 999)}"
        notify_admins(
            f"🟡 <b>طلب شحن جديد عبر بينانس (Binance)</b>\n\n"
            f"👤 العضو : <a href='tg://user?id={user_id}'>{first_name}</a> ({username})\n"
            f"🆔 الايدي : <code>{user_id}</code>\n"
            f"💰 المبلغ المطلوب : <b>{amt} $</b>\n"
            f"🧾 رقم العملية : <code>{txid}</code>",
            [[
                {"text": "✅ تأكيد وإضافة الرصيد", "callback_data": f"approve_pay:{req_id}:{user_id}:{amt}"},
                {"text": "❌ رفض الطلب", "callback_data": f"reject_pay:{req_id}:{user_id}"},
            ]],
        )
        send_msg(user_id, "✅ تم إرسال طلب الشحن للإدارة بنجاح، سيتم مراجعته وإضافة الرصيد خلال دقائق.")

    elif step == "set_stars_rate":
        clear_state(user_id)
        if not text.isdigit() or int(text) <= 0:
            send_msg(user_id, "❌ أرسل عدد النجوم كرقم صحيح فقط (مثال: 50).")
            return
        ps = db.get("payment_settings", {})
        ps["stars_per_usd"] = int(text)
        db.set("payment_settings", ps)
        send_msg(user_id, f"✅ تم تحديث سعر النجوم: كل 1$ = {text} ⭐", [[{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "payment_settings"}]])

    elif step == "set_binance_id":
        clear_state(user_id)
        ps = db.get("payment_settings", {})
        ps["binance_id"] = text
        db.set("payment_settings", ps)
        send_msg(user_id, "✅ تم تحديث بيانات بينانس بنجاح.", [[{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "payment_settings"}]])

    elif step == "broadcast_msg":
        clear_state(user_id)
        sent = 0
        for uk in db.keys("user_%"):
            uid = uk[0].replace("user_", "", 1)
            r = send_msg(uid, text)
            if r.get("ok"):
                sent += 1
        send_msg(user_id, f"✅ تم إرسال الإذاعة إلى <b>{sent}</b> مستخدم.", [[{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "admin_panel"}]])


def handle_callback(cb: dict) -> None:
    cb_id = cb["id"]
    data = cb.get("data", "")
    user_id = cb.get("message", {}).get("chat", {}).get("id", cb["from"]["id"])
    message_id = cb.get("message", {}).get("message_id", 0)

    bans = [str(x) for x in db.get("bad_guys", [])]
    if str(user_id) in bans:
        return

    if data == "noop":
        answer_cb(cb_id)
        return

    if data.startswith("pg:"):
        p = data.split(":")
        action = p[1] if len(p) > 1 else "buy"
        flt = p[2] if len(p) > 2 else "all"
        page = int(p[3]) if len(p) > 3 and p[3].isdigit() else 0

        if action in ("add", "del_account", "del_country", "change_price", "change_sell_price") and not is_admin_user(user_id):
            answer_cb(cb_id, "⚠️ هذا القسم مخصص للإدارة فقط.", True)
            return

        answer_cb(cb_id)
        countries = db.get("countries", [])
        mapping = {
            "buy": ("countries", "main", "price", MSGS["COUNTRY_LIST"]),
            "add": ("rig", "admin_panel", "price", "- اختر الدولة التي تريد إضافة الرقم بها"),
            "del_account": ("show", "admin_panel", "price", "- اختر الدولة التي تريد حذف رقم منها"),
            "del_country": ("delete", "admin_panel", "price", "- اختر الدولة التي تريد حذفها"),
            "change_price": ("chg", "admin_panel", "price", "- اختر الدولة التي تريد تغيير سعرها"),
            "change_sell_price": ("chs", "admin_panel", "sell_price", "- اختر الدولة التي تريد تغيير سعرها\n- سعر البيع هو السعر بجانب اسم الدولة"),
        }
        if action in mapping:
            prefix, back_cb, field, title = mapping[action]
            btns = build_countries_keyboard(countries, prefix, action, back_cb, page, flt, field)
            edit_msg(user_id, message_id, title, btns)
        return

    admin_callbacks = {
        "ajxjao", "reload_countries", "ajxkho", "aksgl", "ajkofgl", "ajkcoingl",
        "bbvjls", "payment_settings", "set_stars_rate", "set_binance_id",
        "bot_stats", "broadcast", "edit_rules", "change_sell_price",
        "change_price", "add_force", "del_force", "set_trust_channel",
        "add_coins", "del_coins", "ban", "unban", "all_of_number",
        "admin_panel", "del_account", "add", "zip_all", "add_country",
        "del_country", "add_admin", "del_admin", "provider_panel",
        "provider_balance", "provider_clear_cache", "provider_set_margin",
        "provider_set_key", "provider_set_url", "provider_set_rate",
    }
    admin_prefixes = (
        "approve_pay:", "approve_pay_", "reject_pay:", "reject_pay_",
        "reply_", "confirm_withdraw_", "chs:", "chs_", "chg:", "chg_",
        "show:", "show_", "v:", "del:", "del_done:", "rig:", "rig_",
        "delete:", "delete_",
    )
    if (data in admin_callbacks or data.startswith(admin_prefixes)) and not is_admin_user(user_id):
        answer_cb(cb_id, "⚠️ هذا الإجراء مخصص للإدارة فقط.", True)
        return

    # ==================== لوحة إدارة المصدر المخفي ====================
    if data == "provider_panel":
        answer_cb(cb_id)
        cfg = provider_cfg(db=db)
        status_txt = "🟢 متصل ومفعّل داخلياً" if provider_is_configured(db=db) else "🟡 بانتظار إدخال مفتاح API من الزر أدناه"
        masked_key = provider_mask_key(str(cfg.get("api_key", "")))
        margin = cfg.get("profit_margin_percent", 25)
        fixed = cfg.get("profit_fixed_usd", 0.15)
        rate = cfg.get("usd_rate_from_provider", 0.011)
        edit_msg(
            user_id,
            message_id,
            f"<b>⚙️︙إدارة مصدر الأرقام (داخلي مخفي بالكامل)</b>\n\n"
            f"📡 الحالة : <b>{status_txt}</b>\n"
            f"🔑 مفتاح API : <code>{masked_key}</code>\n"
            f"📈 نسبة الربح المضافة : <b>{margin}%</b>\n"
            f"💵 أقل هامش ربح ثابت : <b>{fixed} $</b>\n"
            f"💱 معامل التحويل إلى $ : <b>{rate}</b>\n\n"
            "🔒 <i>كل الإعدادات تتم داخل البوت مباشرة بدون فتح أي متصفح، ويبقى الموقع والمفتاح مخفيين تماماً عن المستخدمين.</i>",
            [
                [
                    {"text": "🔑 إدخال / تحديث مفتاح API", "callback_data": "provider_set_key"},
                    {"text": "💰 فحص رصيد المصدر", "callback_data": "provider_balance"},
                ],
                [
                    {"text": "🌐 تعديل رابط المصدر (مخفي)", "callback_data": "provider_set_url"},
                    {"text": "💱 معامل التحويل", "callback_data": "provider_set_rate"},
                ],
                [
                    {"text": "📈 تعديل نسبة الربح", "callback_data": "provider_set_margin"},
                    {"text": "🔄 تحديث الأسعار", "callback_data": "provider_clear_cache"},
                ],
                [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "admin_panel"}],
            ],
        )
        return

    if data == "provider_set_key":
        answer_cb(cb_id)
        set_state(user_id, "set_provider_api_key")
        send_msg(
            user_id,
            "🔑 <b>أرسل الآن مفتاح API الخاص بموقع الأرقام مباشرة هنا:</b>\n\n🔒 <i>سيتم حفظه داخل قاعدة البيانات وحذف رسالتك تلقائياً ليبقى مخفياً تماماً.</i>",
            [[{"text": "❌ إلغاء", "callback_data": "provider_panel"}]],
        )
        return

    if data == "provider_set_url":
        answer_cb(cb_id)
        set_state(user_id, "set_provider_base_url")
        send_msg(
            user_id,
            "🌐 <b>أرسل رابط API للمصدر (يبدأ بـ https://):</b>\n\n🔒 <i>سيبقى مخفياً تماماً عن المستخدمين ولن يظهر في أي رسالة بالبوت.</i>",
            [[{"text": "❌ إلغاء", "callback_data": "provider_panel"}]],
        )
        return

    if data == "provider_set_rate":
        answer_cb(cb_id)
        set_state(user_id, "set_provider_rate")
        send_msg(
            user_id,
            "💱 <b>أرسل معامل التحويل من عملة المصدر إلى الدولار:</b>\n• ارسل <code>1.0</code> إذا كان الموقع يسعّر بالدولار.\n• ارسل <code>0.011</code> إذا كان الموقع يسعّر بالروبل.",
            [[{"text": "❌ إلغاء", "callback_data": "provider_panel"}]],
        )
        return

    if data == "provider_balance":
        res = provider_get_balance(db=db)
        if res["ok"]:
            answer_cb(cb_id, f"💰 رصيد المصدر الحالي: {res['balance']}", True)
        else:
            answer_cb(cb_id, f"⚠️ {res['error']}", True)
        return

    if data == "provider_clear_cache":
        provider_clear_cache()
        answer_cb(cb_id, "✅ تم مسح ذاكرة الأسعار المؤقتة، سيتم تحديثها تلقائياً.", True)
        return

    if data == "provider_set_margin":
        answer_cb(cb_id)
        set_state(user_id, "set_provider_margin")
        send_msg(user_id, "📈 أرسل نسبة الربح المئوية المراد إضافتها فوق سعر المصدر (مثال: 25):")
        return

    if data == "ajxjao":
        answer_cb(cb_id, " - مرحباً بك عزيزي في قسم الأرقام ☎️ .")
        edit_msg(
            user_id,
            message_id,
            "<b>🚀︙مرحباً بك عزيزي بقسم الأرقام</b>\n✅︙يمكنك التحكم في أرقامك ودولك بكل سهولة\n👤︙الأرقام يتم تحديثها تلقائياً\n<b>✳️︙اختر من الأزرار التالية :</b>",
            [
                [{"text": "- عدد أرقام البوت 🚀.", "callback_data": "all_of_number"}],
                [{"text": "- إضافة دولة 🌎.", "callback_data": "add_country"}, {"text": "- حذف دولة ❌.", "callback_data": "del_country"}],
                [{"text": "- إضافة رقم ✅.", "callback_data": "add"}, {"text": "- حذف رقم ⛔.", "callback_data": "del_account"}],
                [{"text": "🔄 تحميل جميع الدول العربية والأجنبية", "callback_data": "reload_countries"}],
                [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "admin_panel"}],
            ],
        )
        return

    if data == "reload_countries":
        all_c = get_all_countries_list()
        db.set("countries", all_c)
        answer_cb(cb_id, f"✅ تم تحميل {len(all_c)} دولة عربية وأجنبية بنجاح!", True)
        return

    if data == "ajxkho":
        answer_cb(cb_id, " - قسم الاشتراك الإجباري 〽️ .")
        edit_msg(user_id, message_id, "<b>〽️︙اختر ماذا تريده من قسم الاشتراك الإجباري</b>", [[{"text": "- إضافة قناة 🌟.", "callback_data": "add_force"}, {"text": "- حذف قناة ⛔.", "callback_data": "del_force"}], [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "admin_panel"}]])
        return

    if data == "aksgl":
        answer_cb(cb_id, " - قسم الأدمنية 👨‍✈️ .")
        edit_msg(user_id, message_id, "<b>👨‍✈️︙اختر ماذا تريده من قسم الأدمنية</b>", [[{"text": "- إضافة أدمن 🤍.", "callback_data": "add_admin"}, {"text": "- حذف أدمن ✖️.", "callback_data": "del_admin"}], [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "admin_panel"}]])
        return

    if data == "ajkofgl":
        answer_cb(cb_id, " - قسم الشراء والبيع ♻️ .")
        edit_msg(user_id, message_id, "<b>♻️︙اختر ماذا تريده من قسم البيع والشراء</b>", [[{"text": "- تغيير سعر شراء 🚀.", "callback_data": "change_price"}, {"text": "- تغيير سعر بيع ✅.", "callback_data": "change_sell_price"}], [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "admin_panel"}]])
        return

    if data == "ajkcoingl":
        answer_cb(cb_id, " - قسم الرصيد .")
        edit_msg(user_id, message_id, "<b>💰︙اختر ماذا تريده من قسم الرصيد</b>", [[{"text": "- إضافة رصيد 💰.", "callback_data": "add_coins"}, {"text": "- خصم رصيد ✨.", "callback_data": "del_coins"}], [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "admin_panel"}]])
        return

    if data == "bbvjls":
        answer_cb(cb_id, " - قسم الحظر .")
        edit_msg(user_id, message_id, "<b>🚫︙اختر ماذا تريده من قسم الحظر</b>", [[{"text": "- حظر شخص 🚫.", "callback_data": "ban"}, {"text": "- إلغاء حظر ✅.", "callback_data": "unban"}], [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "admin_panel"}]])
        return

    if data == "payment_settings":
        answer_cb(cb_id)
        ps = db.get("payment_settings", {"stars_per_usd": 50, "binance_id": "غير محدد"})
        edit_msg(
            user_id,
            message_id,
            f"<b>💳︙إعدادات الدفع الحالية</b>\n\n⭐ سعر 1$ بنجوم تليجرام : <b>{ps.get('stars_per_usd', 50)} ⭐</b>\n🟡 معرف / محفظة بينانس : <code>{ps.get('binance_id', 'غير محدد')}</code>",
            [[{"text": "⭐ تعديل سعر النجوم", "callback_data": "set_stars_rate"}], [{"text": "🟡 تعديل معرف بينانس", "callback_data": "set_binance_id"}], [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "admin_panel"}]],
        )
        return

    if data == "set_stars_rate":
        answer_cb(cb_id)
        set_state(user_id, "set_stars_rate")
        send_msg(user_id, "⭐ أرسل عدد نجوم تليجرام التي تعادل 1$ (مثال: 50):")
        return

    if data == "set_binance_id":
        answer_cb(cb_id)
        set_state(user_id, "set_binance_id")
        send_msg(user_id, "🟡 أرسل معرف Binance Pay ID أو عنوان محفظة USDT الجديد:")
        return

    if data.startswith("approve_pay:") or data.startswith("approve_pay_"):
        sep = ":" if data.startswith("approve_pay:") else "_"
        parts = data.split(sep)
        if sep == ":":
            req_id, target_uid, amt = parts[1], parts[2], round(float(parts[3]), 4)
        else:
            req_id, target_uid, amt = data, parts[2], round(float(parts[3]), 4)
        done = db.get("processed_payments", [])
        if req_id in done:
            answer_cb(cb_id, "⚠️ تم معالجة هذا الطلب مسبقاً.", True)
            return
        done.append(req_id)
        db.set("processed_payments", done)
        new_bal = adjust_user_balance(target_uid, amt)
        answer_cb(cb_id, "✅ تم تأكيد الدفع وإضافة الرصيد.")
        edit_msg(user_id, message_id, f"✅ تم تأكيد شحن مبلغ <b>{amt} $</b> للمستخدم <code>{target_uid}</code> بنجاح.")
        send_msg(target_uid, f"✅ <b>تم قبول طلب الشحن الخاص بك عبر بينانس!</b>\n\n💰 تم إضافة : <b>{amt} $</b>\n💳 رصيدك الحالي : <b>{new_bal} $</b>")
        return

    if data.startswith("reject_pay:") or data.startswith("reject_pay_"):
        sep = ":" if data.startswith("reject_pay:") else "_"
        target_uid = data.split(sep)[2]
        answer_cb(cb_id, "❌ تم رفض الطلب.")
        edit_msg(user_id, message_id, f"❌ تم رفض طلب الشحن للمستخدم <code>{target_uid}</code>.")
        send_msg(target_uid, "❌ عذراً، تم رفض طلب الشحن الخاص بك عبر بينانس. تأكد من صحة البيانات أو تواصل مع الدعم.")
        return

    if data == "bot_stats":
        answer_cb(cb_id)
        users_count = len(db.keys("user_%"))
        acc_count = sum(len(db.get(ak[0], [])) for ak in db.keys("accounts_%"))
        orders_count = len(db.keys("order_%"))
        countries_count = len(db.get("countries", []))
        prov_state = "🟢 مفعّل" if provider_is_configured(db=db) else "🟡 غير مضبوط المفتاح بعد"
        edit_msg(
            user_id,
            message_id,
            f"<b>📊︙إحصائيات البوت</b>\n\n👥 عدد الأعضاء : <b>{users_count}</b>\n📱 الأرقام المحلية المخزنة : <b>{acc_count}</b>\n🧾 إجمالي الطلبات : <b>{orders_count}</b>\n🌎 عدد الدول المضافة : <b>{countries_count}</b>\n📡 مصدر الأرقام المخفي : <b>{prov_state}</b>",
            [[{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "admin_panel"}]],
        )
        return

    if data == "broadcast":
        answer_cb(cb_id)
        set_state(user_id, "broadcast_msg")
        send_msg(user_id, "📢 أرسل الآن نص الإذاعة لإرسالها إلى جميع أعضاء البوت:")
        return

    if data.startswith("reply_"):
        answer_cb(cb_id)
        target_uid = int(data.split("_")[-1])
        set_state(user_id, "reply_to_user", {"target_uid": target_uid})
        send_msg(user_id, "الرجاء إرسال الرسالة التي تريد إرسالها للعضو.")
        return

    if data.startswith("confirm_withdraw_"):
        target_uid = int(data.split("_")[-1])
        answer_cb(cb_id)
        send_msg(target_uid, "- تم تحويل الرصيد بنجاح.")
        edit_msg(user_id, message_id, "تم تأكيد التحويل وإشعار العضو بنجاح.")
        return

    if data == "edit_rules":
        answer_cb(cb_id)
        set_state(user_id, "edit_rules_msg")
        send_msg(user_id, "الرجاء إرسال رسالة القوانين الجديدة.")
        return

    if data == "change_sell_price":
        answer_cb(cb_id)
        btns = build_countries_keyboard(db.get("countries", []), "chs", "change_sell_price", "admin_panel", 0, "all", "sell_price")
        edit_msg(user_id, message_id, "- اختر الدولة التي تريد تغيير سعرها\n- سعر البيع هو السعر بجانب اسم الدولة", btns)
        return

    if data.startswith("chs:") or data.startswith("chs_"):
        answer_cb(cb_id)
        sep = ":" if data.startswith("chs:") else "_"
        p = data.split(sep)
        cc = p[1]
        c = find_country_by_code(cc)
        nm = c["name"] if c else (p[2] if len(p) > 2 else cc)
        set_state(user_id, "chg_sell_price", {"calling_code": cc, "name": nm})
        send_msg(user_id, f"- أرسل الآن سعر البيع الجديد الذي تريد تعيينه لدولة {nm}")
        return

    if data == "change_price":
        answer_cb(cb_id)
        btns = build_countries_keyboard(db.get("countries", []), "chg", "change_price", "admin_panel", 0, "all", "price")
        edit_msg(user_id, message_id, "- اختر الدولة التي تريد تغيير سعرها", btns)
        return

    if data.startswith("chg:") or data.startswith("chg_"):
        answer_cb(cb_id)
        sep = ":" if data.startswith("chg:") else "_"
        p = data.split(sep)
        cc = p[1]
        c = find_country_by_code(cc)
        nm = c["name"] if c else (p[2] if len(p) > 2 else cc)
        set_state(user_id, "chg_buy_price", {"calling_code": cc, "name": nm})
        send_msg(user_id, f"- أرسل الآن السعر الجديد الذي تريد تعيينه لدولة {nm}")
        return

    if data == "add_force":
        answer_cb(cb_id)
        set_state(user_id, "add_force_ch")
        send_msg(user_id, "- أرسل الآن معرف أو رابط قناة الاشتراك الإجباري.")
        return

    if data == "del_force":
        answer_cb(cb_id)
        set_state(user_id, "del_force_ch")
        send_msg(user_id, "- أرسل الآن معرف أو رابط قناة الاشتراك الإجباري لحذفها.")
        return

    if data == "set_trust_channel":
        answer_cb(cb_id)
        set_state(user_id, "set_trust_ch")
        send_msg(user_id, "- أرسل معرف أو رابط قناة إثباتات التسليم.")
        return

    if data == "add_coins":
        answer_cb(cb_id)
        set_state(user_id, "add_coins_uid")
        send_msg(user_id, "- أرسل الآن ايدي الشخص الذي تريد إضافة رصيد له.")
        return

    if data == "del_coins":
        answer_cb(cb_id)
        set_state(user_id, "del_coins_uid")
        send_msg(user_id, "- أرسل الآن ايدي الشخص الذي تريد خصم رصيد منه.")
        return

    if data == "ban":
        answer_cb(cb_id)
        set_state(user_id, "ban_uid")
        send_msg(user_id, "- أرسل الآن ايدي الشخص الذي تريد حظره من استخدام البوت.")
        return

    if data == "unban":
        answer_cb(cb_id)
        set_state(user_id, "unban_uid")
        send_msg(user_id, "- أرسل الآن ايدي الشخص الذي تريد رفع حظره من استخدام البوت.")
        return

    if data == "all_of_number":
        count = sum(len(db.get(k[0], [])) for k in db.keys("accounts_%"))
        answer_cb(cb_id, f"- إجمالي أرقام البوت المحلية المسجلة : {count}.", True)
        return

    if data == "admin_panel":
        answer_cb(cb_id)
        clear_state(user_id)
        edit_msg(user_id, message_id, MSGS["ADMIN_MESSAGE"], get_admin_keyboard())
        return

    if data == "del_account":
        answer_cb(cb_id)
        btns = build_countries_keyboard(db.get("countries", []), "show", "del_account", "admin_panel", 0, "all", "price")
        edit_msg(user_id, message_id, "- اختر الدولة التي تريد حذف رقم منها", btns)
        return

    if data.startswith("show:") or data.startswith("show_"):
        sep = ":" if data.startswith("show:") else "_"
        p = data.split(sep)
        cc = p[1]
        c = find_country_by_code(cc)
        nm = c["name"] if c else (p[2] if len(p) > 2 else cc)
        accounts = db.get(f"accounts_{cc}", [])
        if not accounts:
            answer_cb(cb_id, "- لا توجد حسابات محلية مضافة يدوياً في هذه الدولة حالياً.", True)
            return
        answer_cb(cb_id)
        btns = [[{"text": f"{idx + 1}: +{acc['phone_number']}", "callback_data": f"v:{acc['phone_number']}:{cc}"}] for idx, acc in enumerate(accounts)]
        btns.append([{"text": "رجوع ↩️", "callback_data": "del_account"}])
        edit_msg(user_id, message_id, f"- إليك قائمة الحسابات المسجلة لدولة : {nm}", btns)
        return

    if data.startswith("v:"):
        answer_cb(cb_id)
        _, pn, cc = data.split(":", 2)
        text = "لم يتم العثور على الحساب."
        for i in db.get(f"accounts_{cc}", []):
            if str(i.get("phone_number")) == str(pn):
                text = f"- الحساب : <code>+{i['phone_number']}</code>\n- كلمة السر : <code>{i.get('two-step', '')}</code>\n\n<b>• اختر من الأزرار ما تود فعله بهذا الحساب</b>"
                break
        edit_msg(
            user_id,
            message_id,
            text,
            [
                [{"text": "الحصول على الكود", "callback_data": f"get:{pn}:{cc}"}],
                [{"text": f"+{pn} | Delete ❌", "callback_data": f"del:{pn}:{cc}"}],
                [{"text": "رجوع ↩️", "callback_data": f"show:{cc}"}],
            ],
        )
        return

    if data.startswith("del:"):
        answer_cb(cb_id)
        _, pn, cc = data.split(":", 2)
        edit_msg(
            user_id,
            message_id,
            f"- الرقم : <code>+{pn}</code>\n\n<b>- هل أنت متأكد من حذف الرقم ؟</b>",
            [[{"text": "رجوع ↩️", "callback_data": f"v:{pn}:{cc}"}, {"text": "حذف ❌", "callback_data": f"del_done:{pn}:{cc}"}]],
        )
        return

    if data.startswith("del_done:"):
        answer_cb(cb_id)
        p = data.split(":")
        pn, cc = p[1], p[2]
        c = find_country_by_code(cc)
        nm = c["name"] if c else cc
        info = db.get(f"accounts_{cc}", [])
        deleted = False
        for idx, i in enumerate(info):
            if str(i.get("phone_number")) == str(pn):
                info.pop(idx)
                db.set(f"accounts_{cc}", info)
                deleted = True
                break
        kb = [[{"text": "رجوع ↩️", "callback_data": "admin_panel"}]]
        if deleted:
            edit_msg(user_id, message_id, f"- تم حذف الرقم <code>+{pn}</code> من قائمة الأرقام المسجلة في دولة {nm} ✅", kb)
        else:
            edit_msg(user_id, message_id, f"- فشل حذف الرقم <code>+{pn}</code> من قائمة الأرقام المسجلة في دولة {nm} ❌", kb)
        return

    if data == "add":
        answer_cb(cb_id)
        btns = build_countries_keyboard(db.get("countries", []), "rig", "add", "admin_panel", 0, "all", "price")
        edit_msg(user_id, message_id, "- اختر الدولة التي تريد إضافة الرقم بها", btns)
        return

    if data.startswith("rig:") or data.startswith("rig_"):
        answer_cb(cb_id)
        sep = ":" if data.startswith("rig:") else "_"
        p = data.split(sep)
        cc = p[1]
        c = find_country_by_code(cc)
        nm = c["name"] if c else cc
        pr = c["price"] if c else "0"
        set_state(user_id, "rig_phone", {"calling_code": cc, "name": nm, "price": pr})
        send_msg(user_id, f"- أرسل الآن رقم حساب التليجرام مع رمز النداء لإضافته إلى قائمة حسابات دولة {nm}")
        return

    if data == "zip_all":
        answer_cb(cb_id)
        zip_path = os.path.join(BASE_DIR, "database.zip")
        try:
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                for root, _, files in os.walk(DB_DIR):
                    for fn in files:
                        full = os.path.join(root, fn)
                        rel = os.path.relpath(full, DB_DIR)
                        zf.write(full, rel)
            bot_send("sendDocument", {"chat_id": user_id}, file_field=("document", zip_path, "application/zip"))
        finally:
            if os.path.exists(zip_path):
                try:
                    os.remove(zip_path)
                except Exception:
                    pass
        return

    if data == "add_country":
        answer_cb(cb_id)
        set_state(user_id, "add_country_name")
        send_msg(user_id, "- أرسل الآن الدولة مع العلم الخاص بها مثال:\n- مصر 🇪🇬")
        return

    if data == "del_country":
        answer_cb(cb_id)
        btns = build_countries_keyboard(db.get("countries", []), "delete", "del_country", "admin_panel", 0, "all", "price")
        edit_msg(user_id, message_id, "- اختر الدولة التي تريد حذفها", btns)
        return

    if data.startswith("delete:") or data.startswith("delete_"):
        answer_cb(cb_id)
        sep = ":" if data.startswith("delete:") else "_"
        cc = data.split(sep)[1]
        countries = db.get("countries", [])
        kb = [[{"text": "رجوع ↩️", "callback_data": "del_country"}]]
        for idx, c in enumerate(countries):
            if str(c["calling_code"]) == str(cc):
                countries.pop(idx)
                db.set("countries", countries)
                edit_msg(user_id, message_id, "- تم حذف الدولة بنجاح ✅", kb)
                return
        edit_msg(user_id, message_id, "- فشل حذف الدولة ❌", kb)
        return

    if data == "add_admin":
        answer_cb(cb_id)
        set_state(user_id, "add_admin_uid")
        send_msg(user_id, "- أرسل الآن ايدي الأدمن الذي تريد رفعه")
        return

    if data == "del_admin":
        answer_cb(cb_id)
        set_state(user_id, "del_admin_uid")
        send_msg(user_id, "- أرسل الآن ايدي الأدمن الذي تريد حذفه")
        return

    # ==================== فحص الاشتراك الإجباري لباقي أزرار المستخدم ====================
    missing_ch = check_force_sub(user_id)
    if missing_ch is not None:
        answer_cb(cb_id)
        edit_msg(
            user_id,
            message_id,
            f"- عليك الاشتراك بقناة البوت أولاً لتتمكن من استخدامه.\n\n@{missing_ch}\n- اشترك ثم أرسل /start",
            [
                [{"text": "📢 اشترك في القناة", "url": f"https://t.me/{missing_ch}"}],
                [{"text": "🔄 تحقق من الاشتراك", "callback_data": "main"}],
            ],
        )
        return

    if data == "main":
        answer_cb(cb_id)
        clear_state(user_id)
        coins = get_user_balance(user_id)
        edit_msg(user_id, message_id, MSGS["START_MESSAGE"] % (user_id, coins), get_user_buttons())
        return

    if data == "deposit":
        answer_cb(cb_id)
        clear_state(user_id)
        coins = get_user_balance(user_id)
        edit_msg(
            user_id,
            message_id,
            MSGS["DEPOSIT_MESSAGE"] % coins,
            [
                [{"text": "⭐ نجوم تليجرام (Telegram Stars)", "callback_data": "pay_stars"}],
                [{"text": "🟡 بينانس (Binance Pay)", "callback_data": "pay_binance"}],
                [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "main"}],
            ],
        )
        return

    if data == "pay_stars":
        answer_cb(cb_id)
        ps = db.get("payment_settings", {"stars_per_usd": 50})
        rate = max(1, int(ps.get("stars_per_usd", 50)))
        edit_msg(
            user_id,
            message_id,
            f"⭐ <b>شحن الرصيد عبر نجوم تليجرام</b>\n\n💱 السعر الحالي : <b>1$ = {rate} ⭐</b>\n⚡ يتم إضافة الرصيد تلقائياً وفورياً بعد الدفع.\n\n<b>👇 اختر الباقة المناسبة أو أدخل مبلغاً مخصصاً :</b>",
            [
                [{"text": f"1$ ({rate * 1} ⭐)", "callback_data": "stars_buy_1"}, {"text": f"2$ ({rate * 2} ⭐)", "callback_data": "stars_buy_2"}],
                [{"text": f"5$ ({rate * 5} ⭐)", "callback_data": "stars_buy_5"}, {"text": f"10$ ({rate * 10} ⭐)", "callback_data": "stars_buy_10"}],
                [{"text": "✏️ إدخال مبلغ مخصص ($)", "callback_data": "stars_custom"}],
                [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "deposit"}],
            ],
        )
        return

    if data.startswith("stars_buy_"):
        answer_cb(cb_id)
        usd = float(data.replace("stars_buy_", "", 1))
        ps = db.get("payment_settings", {"stars_per_usd": 50})
        rate = max(1, int(ps.get("stars_per_usd", 50)))
        stars = int(math.ceil(usd * rate))
        bot_send(
            "sendInvoice",
            {
                "chat_id": user_id,
                "title": f"شحن رصيد بقيمة {usd}$",
                "description": f"شحن رصيد في بوت الأرقام عبر نجوم تليجرام ({stars} ⭐)",
                "payload": f"stars_{user_id}_{usd}_{stars}",
                "provider_token": "",
                "currency": "XTR",
                "prices": [{"label": f"شحن {usd}$", "amount": stars}],
            },
        )
        return

    if data == "stars_custom":
        answer_cb(cb_id)
        set_state(user_id, "stars_custom_usd")
        send_msg(user_id, "⭐ أرسل الآن المبلغ الذي تريد شحنه بالدولار (مثال: 3):")
        return

    if data == "pay_binance":
        answer_cb(cb_id)
        ps = db.get("payment_settings", {"binance_id": "لم يتم التعيين"})
        bid = html.escape(str(ps.get("binance_id", "لم يتم التعيين")))
        edit_msg(
            user_id,
            message_id,
            f"🟡 <b>شحن الرصيد عبر بينانس (Binance Pay / USDT)</b>\n\n💳 معرف الدفع / المحفظة :\n<code>{bid}</code>\n\n📌 قم بتحويل المبلغ المطلوب ثم اضغط على زر إرسال الإثبات أدناه:",
            [
                [{"text": "✅ لقد قمت بالتحويل - إرسال الإثبات", "callback_data": "binance_proof"}],
                [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "deposit"}],
            ],
        )
        return

    if data == "binance_proof":
        answer_cb(cb_id)
        set_state(user_id, "binance_amount")
        send_msg(user_id, "💰 أرسل الآن المبلغ الذي قمت بتحويله بالدولار (USDT):")
        return

    if data == "ssart":
        if get_user_balance(user_id) < 1:
            answer_cb(cb_id, " - الحد الأدنى للسحب هو 1$.", True)
            return
        answer_cb(cb_id)
        set_state(user_id, "withdraw_wallet")
        send_msg(user_id, "- أرسل رقم الكاش الخاص بك أو محفظتك.")
        return

    if data == "supper":
        answer_cb(cb_id)
        set_state(user_id, "support_message")
        send_msg(user_id, "أرسل رسالتك وسيتم الرد عليك من قبل الدعم في أقرب وقت.", [[{"text": "رجوع", "callback_data": "main"}]])
        return

    if data == "liscgh":
        answer_cb(cb_id)
        rules_msg = (
            db.get("rules_message")
            if db.exists("rules_message")
            else "مرحباً عزيزي، يجب عليك الالتزام بالقوانين التالية:\n\n1. لا تنشر محتوى غير لائق.\n2. لا تستخدم البوت لأغراض غير قانونية.\n3. التزم بالمتطلبات الموضحة لكل خدمة قبل الشراء.\n4. في حالة وجود مشكلة، تواصل مع الدعم الفني."
        )
        edit_msg(user_id, message_id, rules_msg, [[{"text": "رجوع", "callback_data": "main"}]])
        return

    if data == "transfer":
        answer_cb(cb_id)
        set_state(user_id, "transfer_uid")
        send_msg(user_id, MSGS["TRANSFER_MESSAGE"])
        return

    if data == "sell":
        answer_cb(cb_id)
        set_state(user_id, "sell_phone")
        send_msg(user_id, "• أرسل الآن رقم الهاتف الذي تريد بيعه مع رمز الدولة\n• مثال:\n+20466133155")
        return

    if data.startswith("next_sell:"):
        answer_cb(cb_id)
        edit_msg(user_id, message_id, "<code>- برجاء الانتظار ...</code>")
        phone_full = data.split(":", 1)[1]
        phone_number = phone_full.replace("+", "")
        matched = find_country_by_phone(phone_full)
        if matched is not None:
            session_file = os.path.join(SESSIONS_DIR, f"sell_{phone_number}_{int(time.time())}.session")
            res = mtproto_send_code(phone_full, session_file)
            if res["ok"]:
                set_state(
                    user_id,
                    "sell_otp",
                    {
                        "phone_number": phone_number,
                        "calling_code": matched["calling_code"],
                        "sell_price": matched["sell_price"],
                        "session_file": session_file,
                        "phone_code_hash": res.get("phone_code_hash", ""),
                    },
                )
                send_msg(user_id, "- تم إرسال كود التحقق إلى حسابك على تليجرام.\n\n- أرسل الكود بالتنسيق التالي : 1 2 3 4 5")
            elif res["error"] == "TELETHON_MISSING":
                send_msg(user_id, "⚠️ يرجى تثبيت مكتبة <code>telethon</code> عبر الأمر: <code>pip install telethon</code>")
            else:
                send_msg(user_id, "❌ خطأ: " + html.escape(str(res["error"])))
        return

    if data.startswith("check:"):
        answer_cb(cb_id)
        edit_msg(user_id, message_id, "<code>- برجاء الانتظار ...</code>")
        _, phone_number, calling_code = data.split(":", 2)
        c = find_country_by_code(calling_code)
        if c is not None:
            for acc in db.get(f"accounts_{calling_code}", []):
                if str(acc.get("phone_number")) == str(phone_number):
                    xx = count_ses(acc["session"])
                    if not isinstance(xx, list):
                        send_msg(user_id, f"• حدث خطأ ما رجاءً إعادة تسجيل الرقم مرة أخرى\n\n{xx}")
                        return
                    if len(xx) == 1:
                        sell_price = float(c["sell_price"])
                        adjust_user_balance(user_id, sell_price)
                        send_msg(user_id, f"<b>• تم اجتياز عملية التحقق بنجاح ✅</b>\n\n- الحساب : +{phone_number}\n- الدولة : {c['name']}\n\n<b>• تم إضافة مبلغ {sell_price}$ إلى رصيد حسابك.</b>")
                        notify_admins(f"<b>- قام المستخدم {user_id}</b>👤\n\n- بإضافة حساب إلى البوت.\n- الرقم : +{phone_number}\n- السعر : {sell_price}$\n- الدولة : {c['name']}")
                    else:
                        bm = "".join(f"• {dev}\n" for dev in xx)
                        send_msg(
                            user_id,
                            f"<b>• فشل في إكمال عملية التحقق ❌</b>\n\n- مازالت هناك بعض الجلسات يجب تسجيل الخروج منها.\n\n{bm}\n<b>- قم بحذف جميع الجلسات ماعدا جلسة البوت ثم اضغط تحقق</b> ⚠️",
                            [[{"text": "تحقق ✅", "callback_data": f"check:{phone_number}:{calling_code}"}]],
                        )
                    return
        return

    # ==================== قسم شراء الأرقام: الدول -> الخدمات -> المتطلبات -> السحب ====================
    if data in ("buy", "back"):
        answer_cb(cb_id)
        clear_state(user_id)
        btns = build_countries_keyboard(db.get("countries", []), "countries", "buy", "main", 0, "all", "price")
        edit_msg(user_id, message_id, MSGS["COUNTRY_LIST"], btns)
        return

    if data.startswith("countries:") or data.startswith("countries_"):
        sep = ":" if data.startswith("countries:") else "_"
        cc = data.split(sep)[1]
        view = build_country_services_view(cc, user_id)
        if view is None:
            answer_cb(cb_id, "⚠️ الدولة غير موجودة.", True)
            return
        answer_cb(cb_id)
        edit_msg(user_id, message_id, view["text"], view["buttons"])
        return

    if data.startswith("svc:"):
        p = data.split(":")
        cc, sc = (p[1] if len(p) > 1 else ""), (p[2] if len(p) > 2 else "tg")
        country = find_country_by_code(cc)
        if country is None:
            answer_cb(cb_id, "⚠️ الدولة غير موجودة.", True)
            return
        local_tg = db.get(f"accounts_{cc}", [])
        offers = provider_get_service_offers(cc, country, local_tg if isinstance(local_tg, list) else [], db=db)
        offer = offers.get(sc)
        if offer is None:
            answer_cb(cb_id, "⚠️ الخدمة غير متوفرة حالياً.", True)
            return
        answer_cb(cb_id)
        balance = get_user_balance(user_id)
        reqs = "\n".join(f"{idx + 1}. {r}" for idx, r in enumerate(offer["requirements"]))
        if offer["availability"] == "local":
            status_txt = f"✅ متوفر فوري (عدد {offer['local_count']})"
        elif offer["availability"] == "instant":
            status_txt = f"✅ متوفر فوري (عدد {offer['live_count']})"
        else:
            status_txt = "📩 متاح عبر التوفير الفوري بالطلب"
        text = MSGS["SERVICE_DETAILS_MESSAGE"] % (
            offer["emoji"], country["name"], cc, offer["name"], offer["price"], balance, status_txt, offer["duration_min"], reqs
        )
        edit_msg(
            user_id,
            message_id,
            text,
            [
                [{"text": f"✅ تأكيد شراء الرقم ({offer['price']} $)", "callback_data": f"buy_svc:{cc}:{sc}"}],
                [{"text": "↩️ رجوع للخدمات", "callback_data": f"countries:{cc}"}],
            ],
        )
        return

    if data.startswith("buy_svc:"):
        p = data.split(":")
        cc, sc = (p[1] if len(p) > 1 else ""), (p[2] if len(p) > 2 else "tg")
        country = find_country_by_code(cc)
        if country is None:
            answer_cb(cb_id, "⚠️ الدولة غير موجودة.", True)
            return
        local_tg = db.get(f"accounts_{cc}", [])
        if not isinstance(local_tg, list):
            local_tg = []
        offers = provider_get_service_offers(cc, country, local_tg, db=db)
        offer = offers.get(sc)
        if offer is None:
            answer_cb(cb_id, "⚠️ الخدمة غير متوفرة حالياً.", True)
            return
        price = float(offer["price"])
        balance = get_user_balance(user_id)
        if balance < price:
            answer_cb(cb_id, f"⚠️ رصيدك غير كافٍ ({balance}$). المطلوب: {price}$", True)
            edit_msg(
                user_id,
                message_id,
                f"⚠️ <b>رصيدك الحالي غير كافٍ لإتمام الشراء</b>\n\n💰 سعر الخدمة : <b>{price} $</b>\n💳 رصيدك الحالي : <b>{balance} $</b>\n\nاشحن رصيدك الآن للمتابعة فوراً:",
                [[{"text": "💳 شحن رصيد الآن ⭐", "callback_data": "deposit"}], [{"text": "↩️ رجوع", "callback_data": f"svc:{cc}:{sc}"}]],
            )
            return

        if sc == "tg" and local_tg:
            answer_cb(cb_id)
            chosen = local_tg.pop(random.randrange(len(local_tg)))
            db.set(f"accounts_{cc}", local_tg)
            adjust_user_balance(user_id, -price)
            order_id = f"L{int(time.time())}{random.randint(100, 999)}"
            order = {
                "id": order_id,
                "user_id": int(user_id),
                "source": "local",
                "country_code": cc,
                "country_name": country["name"],
                "service_code": sc,
                "service_name": offer["name"],
                "phone_number": str(chosen["phone_number"]).lstrip("+"),
                "two_step": chosen.get("two-step", ""),
                "session": chosen.get("session", ""),
                "price": price,
                "status": "WAITING",
                "code": "",
                "created_at": int(time.time()),
            }
            save_order(order)
            two_step_line = f"\n🔐 التحقق بخطوتين : <code>{order['two_step']}</code>" if order["two_step"] else ""
            edit_msg(
                user_id,
                message_id,
                f"<b>✅︙تم تسليم رقم {offer['name']} بنجاح!</b>\n\n🌍︙الدولة : <b>{country['name']}</b>\n📞︙الرقم : <code>+{order['phone_number']}</code>{two_step_line}\n💰︙السعر : <b>{price} $</b>\n🆔︙رقم الطلب : <code>{order_id}</code>\n\n📌 <b>اطلب الكود من التطبيق ثم اضغط (📩 طلب كود).</b>",
                [
                    [{"text": "📩 طلب كود", "callback_data": f"ord_check:{order_id}"}],
                    [
                        {"text": "🔁 إعادة طلب الكود", "callback_data": f"ord_resend:{order_id}"},
                        {"text": "❌ إلغاء واسترجاع الرصيد", "callback_data": f"ord_cancel:{order_id}"},
                    ],
                    [{"text": "📋 طلباتي", "callback_data": "my_orders"}],
                ],
            )
            return

        if provider_is_configured(db=db):
            pull = provider_get_number(cc, sc, db=db)
            if pull["ok"]:
                answer_cb(cb_id)
                adjust_user_balance(user_id, -price)
                order_id = f"P{int(time.time())}{random.randint(100, 999)}"
                order = {
                    "id": order_id,
                    "user_id": int(user_id),
                    "source": "remote",
                    "activation_id": pull["activation_id"],
                    "country_code": cc,
                    "country_name": country["name"],
                    "service_code": sc,
                    "service_name": offer["name"],
                    "phone_number": pull["phone_number"],
                    "price": price,
                    "status": "WAITING",
                    "code": "",
                    "created_at": int(time.time()),
                }
                save_order(order)
                edit_msg(
                    user_id,
                    message_id,
                    MSGS["ORDER_NUMBER_MESSAGE"] % (country["name"], offer["name"], order["phone_number"], price, order_id),
                    [
                        [{"text": "📩 طلب كود", "callback_data": f"ord_check:{order_id}"}],
                        [
                            {"text": "🔁 إعادة طلب الكود", "callback_data": f"ord_resend:{order_id}"},
                            {"text": "❌ إلغاء واسترجاع الرصيد", "callback_data": f"ord_cancel:{order_id}"},
                        ],
                        [{"text": "📋 طلباتي", "callback_data": "my_orders"}],
                    ],
                )
                return

        answer_cb(cb_id)
        edit_msg(
            user_id,
            message_id,
            f"⏳ <b>يتم الآن تحديث مخزون خدمة {offer['name']} في {country['name']}</b>\n\n💰 السعر : <b>{price} $</b>\nيمكنك إرسال طلب توفير فوري للإدارة ليصلك الرقم والكود مباشرة دون خصم رصيدك حتى يتوفر، أو اختيار دولة/خدمة أخرى:",
            [
                [{"text": "📩 إرسال طلب توفير رقم فوري", "callback_data": f"req_svc:{cc}:{sc}"}],
                [{"text": "↩️ اختيار خدمة أخرى", "callback_data": f"countries:{cc}"}],
                [{"text": "🌍 اختيار دولة أخرى", "callback_data": "buy"}],
            ],
        )
        return

    if data.startswith("req_svc:"):
        p = data.split(":")
        cc, sc = (p[1] if len(p) > 1 else ""), (p[2] if len(p) > 2 else "tg")
        country = find_country_by_code(cc)
        svc = get_service_by_code(sc)
        if country is None or svc is None:
            answer_cb(cb_id, "⚠️ بيانات الطلب غير مكتملة.", True)
            return
        answer_cb(cb_id, "✅ تم إرسال طلبك للإدارة!")
        notify_admins(
            f"📩 <b>طلب رقم جديد من عميل</b>\n\n🆔 العميل : <code>{user_id}</code>\n🌍 الدولة : <b>{country['name']}</b> (<code>{cc}</code>)\n🧩 الخدمة : <b>{svc['emoji']} {svc['name']}</b>",
            [[{"text": "💬 مراسلة العميل", "callback_data": f"reply_{user_id}"}]],
        )
        edit_msg(
            user_id,
            message_id,
            f"✅ <b>تم إرسال طلبك بنجاح!</b>\n\n🌍 الدولة : <b>{country['name']}</b>\n🧩 الخدمة : <b>{svc['name']}</b>\n\nسيتم التواصل معك فور توفر الرقم. لم يتم خصم أي مبلغ من رصيدك.",
            [[{"text": "↩️ العودة للقائمة الرئيسية", "callback_data": "main"}]],
        )
        return

    # ==================== زر طلب كود مباشر ====================
    if data == "req_code_menu":
        answer_cb(cb_id)
        waiting = [o for o in get_user_orders(user_id, 20) if o.get("status") == "WAITING"]
        if not waiting:
            edit_msg(
                user_id,
                message_id,
                "📩 <b>قسم طلب الكود</b>\n\nلا توجد لديك أرقام بانتظار الكود حالياً.\nاضغط (شراء رقم) لاختيار الدولة والخدمة والحصول على رقم فوري ثم طلب الكود مباشرة داخل البوت:",
                [
                    [{"text": "🛒 شراء رقم الآن", "callback_data": "buy"}],
                    [{"text": "📋 طلباتي وأرقامي", "callback_data": "my_orders"}],
                    [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "main"}],
                ],
            )
            return
        text = "<b>📩︙طلب كود التفعيل</b>\n\nاختر الرقم الذي تريد طلب أو جلب الكود له الآن:\n\n"
        btns = []
        for o in waiting:
            text += f"⏳ <b>{o['service_name']}</b> ({o['country_name']}) — <code>+{o['phone_number']}</code>\n"
            btns.append([
                {"text": f"📩 طلب كود +{o['phone_number']}", "callback_data": f"ord_check:{o['id']}"},
                {"text": "🔁 إعادة طلب", "callback_data": f"ord_resend:{o['id']}"},
            ])
        btns.append([{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "main"}])
        edit_msg(user_id, message_id, text, btns)
        return

    if data.startswith("ord_resend:"):
        order_id = data.split(":", 1)[1]
        order = get_order(order_id)
        if order is None or str(order.get("user_id")) != str(user_id):
            answer_cb(cb_id, "⚠️ الطلب غير موجود.", True)
            return
        if order.get("status") != "WAITING":
            answer_cb(cb_id, "⚠️ هذا الطلب لم يعد بانتظار كود.", True)
            return
        if order.get("source") == "local":
            fetched = get_code(order.get("session", ""))
            if fetched.isdigit():
                order["status"] = "COMPLETED"
                order["code"] = fetched
                save_order(order)
                publish_trust_message(order["country_name"], order["service_name"], order["phone_number"], order["price"], user_id, fetched)
                answer_cb(cb_id, f"✅ وصل الكود: {fetched}", True)
                edit_msg(user_id, message_id, f"<b>✅︙وصل كود التفعيل بنجاح!</b>\n\n📞 الرقم : <code>+{order['phone_number']}</code>\n📥 الكود : <code>{fetched}</code>", [[{"text": "↩️ القائمة الرئيسية", "callback_data": "main"}]])
            else:
                answer_cb(cb_id, "📩 تم إرسال طلب الكود، انتظر لحظات ثم اضغط (📩 طلب كود).", True)
            return
        ok = provider_request_resend(str(order.get("activation_id", "")), db=db)
        if ok:
            answer_cb(cb_id, "✅ تم إرسال طلب إعادة إرسال الكود بنجاح! انتظر 20-60 ثانية ثم اضغط (📩 طلب كود).", True)
        else:
            answer_cb(cb_id, "⏳ يرجى الانتظار قليلاً ثم الضغط على (📩 طلب كود) لتحديث الحالة.", True)
        return

    if data.startswith("ord_check:"):
        order_id = data.split(":", 1)[1]
        order = get_order(order_id)
        if order is None or str(order.get("user_id")) != str(user_id):
            answer_cb(cb_id, "⚠️ الطلب غير موجود.", True)
            return
        if order.get("status") == "COMPLETED" and order.get("code"):
            answer_cb(cb_id, f"✅ الكود: {order['code']}", True)
            return
        if order.get("status") == "CANCELLED":
            answer_cb(cb_id, "❌ هذا الطلب ملغى مسبقاً.", True)
            return

        code = ""
        if order.get("source") == "local":
            fetched = get_code(order.get("session", ""))
            if fetched.isdigit():
                code = fetched
        else:
            st = provider_get_status(str(order.get("activation_id", "")), db=db)
            if st["state"] == "CODE" and st["code"]:
                code = st["code"]
                provider_set_status(str(order.get("activation_id", "")), 6, db=db)
            elif st["state"] == "CANCELLED":
                order["status"] = "CANCELLED"
                save_order(order)
                new_bal = adjust_user_balance(user_id, float(order["price"]))
                answer_cb(cb_id, "تم إلغاء الرقم واسترجاع الرصيد.", True)
                edit_msg(user_id, message_id, f"❌ تم إلغاء الطلب <code>{order_id}</code> لانتهاء المهلة وتم استرجاع <b>{order['price']} $</b>.\n💳 رصيدك الحالي: <b>{new_bal} $</b>", [[{"text": "↩️ القائمة الرئيسية", "callback_data": "main"}]])
                return

        if code:
            order["status"] = "COMPLETED"
            order["code"] = code
            save_order(order)
            publish_trust_message(order["country_name"], order["service_name"], order["phone_number"], order["price"], user_id, code)
            answer_cb(cb_id, "✅ وصل كود التفعيل!")
            two_step_line = f"\n🔐 التحقق بخطوتين : <code>{order['two_step']}</code>" if order.get("two_step") else ""
            edit_msg(
                user_id,
                message_id,
                f"<b>✅︙وصل كود التفعيل بنجاح!</b>\n\n🌍︙الدولة : <b>{order['country_name']}</b>\n🧩︙الخدمة : <b>{order['service_name']}</b>\n📞︙الرقم : <code>+{order['phone_number']}</code>{two_step_line}\n📥︙الكود : <code>{code}</code>\n\n🎉 نتمنى لك استخداماً سعيداً!",
                [[{"text": "🌍 شراء رقم آخر", "callback_data": "buy"}, {"text": "↩️ القائمة الرئيسية", "callback_data": "main"}]],
            )
        else:
            answer_cb(cb_id, "⏳ لم يصل الكود بعد، انتظر قليلاً ثم اضغط (📩 طلب كود) مجدداً.", True)
        return

    if data.startswith("ord_cancel:"):
        order_id = data.split(":", 1)[1]
        order = get_order(order_id)
        if order is None or str(order.get("user_id")) != str(user_id):
            answer_cb(cb_id, "⚠️ الطلب غير موجود.", True)
            return
        if order.get("status") != "WAITING":
            answer_cb(cb_id, "⚠️ لا يمكن إلغاء هذا الطلب في حالته الحالية.", True)
            return
        if order.get("source") == "local":
            accounts = db.get(f"accounts_{order['country_code']}", [])
            accounts.append({
                "phone_number": order["phone_number"],
                "two-step": order.get("two_step", ""),
                "session": order.get("session", ""),
            })
            db.set(f"accounts_{order['country_code']}", accounts)
        else:
            provider_set_status(str(order.get("activation_id", "")), 8, db=db)
        order["status"] = "CANCELLED"
        save_order(order)
        new_bal = adjust_user_balance(user_id, float(order["price"]))
        answer_cb(cb_id, f"✅ تم الإلغاء واسترجاع {order['price']} $ إلى رصيدك!", True)
        edit_msg(
            user_id,
            message_id,
            f"❌ <b>تم إلغاء الطلب واسترجاع الرصيد بنجاح</b>\n\n🆔 رقم الطلب : <code>{order_id}</code>\n💰 المبلغ المسترجع : <b>{order['price']} $</b>\n💳 رصيدك الحالي : <b>{new_bal} $</b>",
            [[{"text": "🌍 العودة للدول", "callback_data": "buy"}, {"text": "↩️ القائمة الرئيسية", "callback_data": "main"}]],
        )
        return

    if data == "my_orders":
        answer_cb(cb_id)
        orders = get_user_orders(user_id, 10)
        if not orders:
            edit_msg(
                user_id,
                message_id,
                "📋 <b>ليس لديك طلبات أرقام حتى الآن.</b>\n\nاختر دولة وخدمة لبدء الشراء الآن:",
                [[{"text": "🛒 شراء رقم الآن", "callback_data": "buy"}], [{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "main"}]],
            )
            return
        text = "<b>📋︙آخر طلباتك وأرقامك :</b>\n\n"
        btns = []
        for o in orders:
            st_icon = "✅" if o.get("status") == "COMPLETED" else ("❌" if o.get("status") == "CANCELLED" else "⏳")
            code_txt = f" | الكود: <code>{o['code']}</code>" if o.get("code") else ""
            text += f"{st_icon} <b>{o['service_name']}</b> ({o['country_name']}) — <code>+{o['phone_number']}</code>{code_txt}\n"
            if o.get("status") == "WAITING":
                btns.append([
                    {"text": f"📩 طلب كود +{o['phone_number']}", "callback_data": f"ord_check:{o['id']}"},
                    {"text": "❌ إلغاء", "callback_data": f"ord_cancel:{o['id']}"},
                ])
        btns.append([{"text": "⦉ رجوع ⬅️ ⦊", "callback_data": "main"}])
        edit_msg(user_id, message_id, text, btns)
        return

    if data.startswith("get:") and is_admin_user(user_id):
        answer_cb(cb_id)
        p = data.split(":")
        pn, cc = p[1], p[2]
        c = find_country_by_code(cc)
        nm = c["name"] if c else cc
        pr = c["price"] if c else "0"
        info = db.get(f"accounts_{cc}", [])
        kb = [[{"text": "رجوع ↩️", "callback_data": "admin_panel"}]]
        for idx, i in enumerate(info):
            if str(i.get("phone_number")) == str(pn):
                code = get_code(i.get("session", ""))
                if code.isdigit():
                    text = f"الحساب : <code>+{i['phone_number']}</code>\nتحقق بخطوتين : <code>{i.get('two-step', '')}</code>\n✅ الكود : <code>{code}</code>"
                    publish_trust_message(nm, "تليجرام 💙", str(pn), pr, user_id, code)
                    info.pop(idx)
                    db.set(f"accounts_{cc}", info)
                else:
                    text = f"الحساب : <code>+{i['phone_number']}</code>\nتحقق بخطوتين : <code>{i.get('two-step', '')}</code>\n❌ الكود : <code>{code}</code>\n\nلم يتم إيجاد الكود."
                send_msg(user_id, text, kb)
                return
        return

    if data.startswith("buy:") or data.startswith("buy_"):
        sep = ":" if data.startswith("buy:") else "_"
        cc = data.split(sep)[1]
        view = build_country_services_view(cc, user_id)
        if view is not None:
            answer_cb(cb_id)
            edit_msg(user_id, message_id, view["text"], view["buttons"])
        else:
            answer_cb(cb_id, "⚠️ الدولة غير موجودة.", True)


def process_update(update: dict) -> None:
    try:
        if "pre_checkout_query" in update:
            pcq = update["pre_checkout_query"]
            bot_send("answerPreCheckoutQuery", {"pre_checkout_query_id": pcq["id"], "ok": True})
        elif "message" in update:
            handle_message(update["message"])
        elif "callback_query" in update:
            handle_callback(update["callback_query"])
    except Exception as e:
        print(f"[ERROR] {e}", flush=True)


def run_polling() -> None:
    print(f"Bot @{BOT_USERNAME} is running (Python Long-Polling)...", flush=True)
    # إزالة أي Webhook سابق ليعمل البوت مباشرة بدون متصفح
    bot_send("deleteWebhook", {"drop_pending_updates": False})
    offset = 0
    while True:
        res = bot_send(
            "getUpdates",
            {
                "offset": offset,
                "timeout": 25,
                "allowed_updates": ["message", "callback_query", "pre_checkout_query"],
            },
        )
        if res.get("ok") and isinstance(res.get("result"), list):
            for upd in res["result"]:
                offset = max(offset, int(upd.get("update_id", 0)) + 1)
                process_update(upd)
        else:
            time.sleep(2)


if __name__ == "__main__":
    run_polling()
