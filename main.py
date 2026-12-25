#!/usr/bin/env python
# -*- coding: utf-8 -*-
# حقوق المطور: الـمـطـور زيڪو الأسـطـورة♕•™

import os
import math
import json
import shutil
import time
import datetime
import random
import asyncio
import re

try:
    import requests
    from telethon.sessions import StringSession
    from kvsqlite.sync import Client as uu
    from telethon.tl.types import (
        KeyboardButtonUrl,
        KeyboardButton,
        ReplyInlineMarkup,
        DocumentAttributeFilename,
        InputPeerUser,
        InputPeerChannel,
        UpdateBotPrecheckoutQuery,
        UpdateNewMessage,
        MessageActionPaymentSentMe,
    )
    from telethon import TelegramClient, events, functions, types, Button
    from telethon.errors import (
        ApiIdInvalidError,
        PhoneNumberInvalidError,
        PhoneCodeInvalidError,
        PhoneCodeExpiredError,
        SessionPasswordNeededError,
        PasswordHashInvalidError,
    )
    from telethon.errors.rpcerrorlist import UserDeactivatedBanError
    from telethon.tl.functions.account import GetAuthorizationsRequest
    from telethon.tl.functions.messages import GetHistoryRequest
    from plugins.messages import *
    from plugins.get_code import *
    from plugins.SessionConverter import *
    from plugins.countries import get_all_countries_list
except Exception:
    os.system("python3 set_module.py")
    try:
        import requests
        from telethon.sessions import StringSession
        from kvsqlite.sync import Client as uu
        from telethon.tl.types import (
            KeyboardButtonUrl,
            KeyboardButton,
            DocumentAttributeFilename,
            InputPeerUser,
            InputPeerChannel,
            UpdateBotPrecheckoutQuery,
            UpdateNewMessage,
            MessageActionPaymentSentMe,
        )
        from telethon import TelegramClient, events, functions, types, Button
        from telethon.errors import (
            ApiIdInvalidError,
            PhoneNumberInvalidError,
            PhoneCodeInvalidError,
            PhoneCodeExpiredError,
            SessionPasswordNeededError,
            PasswordHashInvalidError,
        )
        from telethon.errors.rpcerrorlist import UserDeactivatedBanError
        from telethon.tl.functions.account import GetAuthorizationsRequest
        from telethon.tl.functions.messages import GetHistoryRequest
        from plugins.messages import *
        from plugins.get_code import *
        from plugins.SessionConverter import *
        from plugins.countries import get_all_countries_list
    except Exception as errors:
        print("An Error with: " + str(errors))
        exit(0)


# ==================== الإعدادات الأساسية ====================
if not os.path.isdir("database"):
    os.mkdir("database")

API_ID = "1724716"
API_HASH = "00b2d8f59c12c1b9a4bc63b70b461b2f"
admin = 1302618546
admin2 = 8304874598
new_password = "Visco"  # التحقق بخطوتين للحسابات التي سيتم بيعها
token = "9203662009:AAFGqkUQMWSuXYoi5YvmFcWDhGaNaNtDvI4"
bot_username = "dark_qqp_bot"
dev_username = "dsjnk1001"

client = TelegramClient("BotSession", api_id=API_ID, api_hash=API_HASH).start(bot_token=token)
bot = client

# Create DataBase
db = uu("database/KingA.ss", "bot")

if not db.exists("accounts"):
    db.set("accounts", [])

if not db.exists("countries") or not db.get("countries"):
    db.set("countries", get_all_countries_list())

if not db.exists("bad_guys"):
    db.set("bad_guys", [])

if not db.exists("force"):
    db.set("force", [])

if not db.exists("admins"):
    db.set("admins", [admin, admin2])
else:
    cur_admins = [int(a) for a in db.get("admins")]
    changed = False
    for aid in (admin, admin2):
        if aid not in cur_admins:
            cur_admins.append(aid)
            changed = True
    if changed:
        db.set("admins", cur_admins)

if not db.exists("payment_settings"):
    db.set("payment_settings", {
        "stars_per_usd": 50,
        "binance_id": "لم يتم تعيين معرف بينانس بعد",
    })


# ==================== دوال مساعدة ====================
def bot_api(method, payload=None):
    url = f"https://api.telegram.org/bot{token}/{method}"
    try:
        r = requests.post(url, json=payload or {}, timeout=20)
        return r.json()
    except Exception:
        return {}


def is_admin_user(user_id):
    admins = [int(a) for a in (db.get("admins") if db.exists("admins") else [admin, admin2])]
    return int(user_id) in (admin, admin2) or int(user_id) in admins


def check_vip(user):
    user_id = int(user)
    if db.exists(f"vip_{user_id}"):
        users = db.get(f"vip_{user_id}")
        noww = time.time()
        last_time = users["vip"]
        timeee = int(db.get(f"vip_{user_id}_time"))
        WAIT_TIMEE = int(timeee) * 24 * 60 * 60
        elapsed_time = noww - last_time
        if elapsed_time < WAIT_TIMEE:
            return int(WAIT_TIMEE - elapsed_time)
    return None


def find_country_by_code(calling_code):
    for c in db.get("countries"):
        if str(c.get("calling_code")) == str(calling_code):
            return c
    return None


def get_admin_keyboard():
    return [
        [Button.inline("- اعدادات الارقام 🚀 .", data="ajxjao")],
        [
            Button.inline("- الاشتراك الاجباري 〽️.", data="ajxkho"),
            Button.inline("- قسم الادمنيه 👨‍✈️.", data="aksgl"),
        ],
        [
            Button.inline("- قسم البيع و الشراء 💰 .", data="ajkofgl"),
            Button.inline("💳 اعدادات الدفع ⭐.", data="payment_settings"),
        ],
        [
            Button.inline("- قسم الرصيد 🤍.", data="ajkcoingl"),
            Button.inline("- قسم الحظر 🚫.", data="bbvjls"),
        ],
        [
            Button.inline("- قناة اثباتات التسليم 🖤 .", data="set_trust_channel"),
            Button.inline("- تعديل رسالة القوانين 🔐 .", data="edit_rules"),
        ],
        [
            Button.inline("📢 قسم الإذاعة", data="broadcast"),
            Button.inline("📊 إحصائيات البوت", data="bot_stats"),
        ],
        [Button.inline("📦 نسخة احتياطية (Backup)", data="zip_all")],
    ]


def get_user_buttons():
    return [
        [
            Button.inline("- شراء رقم ✅ .", data="buy"),
            Button.inline("💳 شحن رصيد ⭐.", data="deposit"),
        ],
        [
            Button.inline("- سحب رصيد 💰.", data="ssart"),
            Button.inline("- تحويل رصيد ♻️.", data="transfer"),
        ],
        [
            Button.inline("- الدعم 👨‍✈️.", data="supper"),
            Button.inline("- القوانين 🔐.", data="liscgh"),
        ],
        [
            Button.inline("- بيع حساب 🚀.", data="sell"),
            Button.url("👨‍💻 مراسلة المطور", f"https://t.me/{dev_username}"),
        ],
    ]


def build_countries_keyboard(countries, item_prefix, nav_action, back_cb, page=0, flt="all", price_field="price"):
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
    page = max(0, min(int(page), total_pages - 1))
    sliced = filtered[page * per_page : (page + 1) * per_page]

    buttons = [
        [
            Button.inline(("✅ " if flt == "all" else "") + "🌍 الكل", data=f"pg:{nav_action}:all:0"),
            Button.inline(("✅ " if flt == "arab" else "") + "🌙 العربية", data=f"pg:{nav_action}:arab:0"),
            Button.inline(("✅ " if flt == "foreign" else "") + "🌐 الأجنبية", data=f"pg:{nav_action}:foreign:0"),
        ]
    ]

    row = []
    for c in sliced:
        cc = c["calling_code"]
        nm = c["name"]
        pr = c.get(price_field, c.get("price", "0"))
        btn = Button.inline(f"{nm} : {pr} $", data=f"{item_prefix}:{cc}")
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
            nav_row.append(Button.inline("السابق ➡️", data=f"pg:{nav_action}:{flt}:{page - 1}"))
        nav_row.append(Button.inline(f"📄 {page + 1}/{total_pages}", data="noop"))
        if page < total_pages - 1:
            nav_row.append(Button.inline("⬅️ التالي", data=f"pg:{nav_action}:{flt}:{page + 1}"))
        buttons.append(nav_row)

    buttons.append([Button.inline("رجوع ↩️", data=back_cb)])
    return buttons


async def check_force_sub(user_id):
    force = db.get("force") if db.exists("force") else []
    for channel in force:
        try:
            await client(functions.channels.GetParticipantRequest(
                channel=channel,
                participant=user_id,
            ))
        except Exception:
            return channel
    return None


# ==================== معالجة دفع نجوم تليجرام (Telegram Stars) ====================
@client.on(events.Raw(types=[UpdateBotPrecheckoutQuery]))
async def handle_pre_checkout(event):
    bot_api("answerPreCheckoutQuery", {
        "pre_checkout_query_id": str(event.query_id),
        "ok": True,
    })


@client.on(events.Raw(types=[UpdateNewMessage]))
async def handle_successful_payment(event):
    msg = getattr(event, "message", None)
    if not msg:
        return
    action = getattr(msg, "action", None)
    if isinstance(action, MessageActionPaymentSentMe):
        try:
            payload = action.payload.decode("utf-8", errors="ignore")
            parts = payload.split("_")
            if parts[0] == "stars" and len(parts) >= 4:
                pay_uid = int(parts[1])
                usd_amt = float(parts[2])
                stars = int(parts[3])
                u = db.get(f"user_{pay_uid}") if db.exists(f"user_{pay_uid}") else {"coins": 0, "id": pay_uid}
                u["coins"] = round(float(u["coins"]) + usd_amt, 4)
                db.set(f"user_{pay_uid}", u)
                await bot.send_message(
                    pay_uid,
                    f"✅ **تم شحن رصيدك بنجاح عبر نجوم تليجرام ⭐!**\n\n💰 المبلغ المضاف : **{usd_amt} $** ({stars} ⭐)\n💳 رصيدك الحالي : **{u['coins']} $**",
                )
                await bot.send_message(
                    admin,
                    f"⭐ **عملية شحن جديدة عبر نجوم تليجرام**\n\n🆔 المستخدم : `{pay_uid}`\n⭐ النجوم : {stars}\n💰 الرصيد المضاف : {usd_amt} $",
                )
        except Exception as e:
            print("Payment error:", e)


# ==================== الأوامر الأساسية ====================
@client.on(events.NewMessage(pattern="/sell_price", func=lambda x: x.is_private))
async def sell_price_cmd(event):
    countries = db.get("countries")
    text = ""
    for i in countries:
        text += f'{i["name"]} ({i["calling_code"]}): {i["sell_price"]}$\n'
    await event.reply(text if text else "- لا توجد دول مضافة حالياً.")


@client.on(events.NewMessage(pattern="/start", func=lambda x: x.is_private))
async def start_cmd(event):
    user_id = event.chat_id
    bans = db.get("bad_guys") if db.exists("bad_guys") else []
    if user_id in bans or str(user_id) in bans:
        return

    missing_channel = await check_force_sub(user_id)
    if missing_channel:
        await event.reply(
            f"**⚠️︙عذراً عزيزي يجب عليك الاشتراك بقناة البوت**\n"
            f"🚀︙القناه يتم بها عمليات تحديث البوت \n"
            f"✨︙رابط القناه : @{missing_channel} \n\n• اشترك في القناه ثم أرسل : /start",
            buttons=[
                [Button.url("📢 اشترك في القناة", f"https://t.me/{missing_channel}")],
                [Button.inline("🔄 تحقق من الاشتراك", data="main")],
            ],
        )
        return

    keyboard = get_admin_keyboard()
    buttons = get_user_buttons()

    if not db.exists(f"user_{user_id}"):
        db.set(f"user_{user_id}", {"coins": 0, "id": user_id})
        if is_admin_user(user_id):
            await event.reply(msgs["ADMIN_MESSAGE"], buttons=keyboard)
        await event.reply(msgs["START_MESSAGE"].format(event.chat_id, 0), buttons=buttons)

        user_info = await client.get_entity(user_id)
        members = len(list(db.keys("user_%")))
        username = "None" if user_info.username is None else "@" + str(user_info.username)
        await bot.send_message(
            admin,
            f'• دخل شخص جديد الي البوت الخاص بك 👾\n\n- معلومات المستخدم الجديد .\n\n- اسمه : <a href="tg://user?id={user_id}">{user_info.first_name}</a>\n- معرفه : {username}\n- ايديه : {user_id}\n\n• اجمالي الاعضاء : {members}',
            parse_mode="html",
        )
    else:
        coins = db.get(f"user_{user_id}")["coins"]
        if is_admin_user(user_id):
            await event.reply(msgs["ADMIN_MESSAGE"], buttons=keyboard)
        await event.reply(msgs["START_MESSAGE"].format(event.chat_id, coins), buttons=buttons)


# ==================== أقسام الأدمن الرئيسية ====================
@bot.on(events.CallbackQuery(pattern=b"^ajxjao$"))
async def numgpv_button(event):
    await event.answer(" - مرحباً بك عزيزي في قسم الارقام ☎️ .")
    await event.edit(
        "** 🚀︙مرحبا بك عزيزي بقسم الارقام ** \n ✅︙يمكنك التحكم في ارقامك بكل سهوله \n 👤︙الارقام يتم تحديثها تلقائي \n **✳️︙ماذا تنتظر اذهب الان للتحكم في الارقام **",
        buttons=[
            [Button.inline("- عدد ارقام البوت 🚀.", data="all_of_number")],
            [
                Button.inline("- اضافة دوله 🌎.", data="add_country"),
                Button.inline("- حذف دوله ❌.", data="del_country"),
            ],
            [
                Button.inline("- اضافة رقم ✅.", data="add"),
                Button.inline("- حذف رقم ⛔.", data="del_account"),
            ],
            [Button.inline("🔄 تحميل جميع الدول العربية والأجنبية", data="reload_countries")],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")],
        ],
    )


@bot.on(events.CallbackQuery(pattern=b"^ajxkho$"))
async def force_section(event):
    await event.answer(" - مرحباً بك عزيزي في قسم الاشتراك الاجباري 〽️️ .")
    await event.edit(
        "** 〽️︙اختر ماذا تريده من قسم الاشتراك الاجباري **",
        buttons=[
            [
                Button.inline("- اضافة قناه 🌟.", data="add_force"),
                Button.inline("- حذف قناه ⛔.", data="del_force"),
            ],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")],
        ],
    )


@bot.on(events.CallbackQuery(pattern=b"^aksgl$"))
async def admins_section(event):
    await event.answer(" - مرحباً بك عزيزي في قسم الادمنيه 👨‍✈️️ .")
    await event.edit(
        "** 👨‍✈️️︙اختر ماذا تريده من قسم الادمنيه **",
        buttons=[
            [
                Button.inline("- اضافة ادمن 🤍.", data="add_admin"),
                Button.inline("- حذف ادمن ✖️.", data="del_admin"),
            ],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")],
        ],
    )


@bot.on(events.CallbackQuery(pattern=b"^ajkofgl$"))
async def buy_sell_section(event):
    await event.answer(" - مرحباً بك عزيزي في قسم الشراء و البيع♻️ .")
    await event.edit(
        "**♻️︙اختر ماذا تريده من قسم البيع و الشراء **",
        buttons=[
            [
                Button.inline("- تغيير سعر شراء 🚀.", data="change_price"),
                Button.inline("- تغيير سعر بيع ✅.", data="change_sell_price"),
            ],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")],
        ],
    )


@bot.on(events.CallbackQuery(pattern=b"^ajkcoingl$"))
async def coins_section(event):
    await event.answer(" - مرحباً بك عزيزي في قسم النقاط .")
    await event.edit(
        "**💰︙اختر ماذا تريده من قسم النقاط **",
        buttons=[
            [
                Button.inline("- اضافة رصيد 💰.", data="add_coins"),
                Button.inline("- خصم رصيد ✨.", data="del_coins"),
            ],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")],
        ],
    )


@bot.on(events.CallbackQuery(pattern=b"^bbvjls$"))
async def ban_section(event):
    await event.answer(" - مرحباً بك عزيزي في قسم الحظر .")
    await event.edit(
        "**🚫︙اختر ماذا تريده من قسم الحظر **",
        buttons=[
            [
                Button.inline("- حظر شخص 🚫.", data="ban"),
                Button.inline("- الغاء حظر ✅.", data="unban"),
            ],
            [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")],
        ],
    )


@bot.on(events.CallbackQuery(pattern=b"^reply_"))
async def reply_button(event):
    data = event.data.decode("utf-8")
    target_uid = int(data.split("_")[-1])
    async with bot.conversation(event.chat_id) as conv:
        await conv.send_message("الرجاء إرسال الرسالة التي تريد إرسالها للعضو.")
        response = await conv.get_response()
        await bot.send_message(target_uid, f"رسالة من الدعم: {response.text}")
        await conv.send_message("تم إرسال الرسالة للعضو بنجاح.")


@bot.on(events.CallbackQuery(pattern=b"^ssart$"))
async def withdraw_balance(event):
    user_id = event.chat_id
    user_data = db.get(f"user_{user_id}")
    if user_data["coins"] < 1:
        await event.answer(" - الحد الأدنى للسحب هو 1$.", alert=True)
        return
    async with bot.conversation(user_id) as conv:
        await conv.send_message("- أرسل رقم الكاش الخاص بك أو محفظتك.")
        cash_info = await conv.get_response()
        await conv.send_message("- أدخل الكمية التي تريد سحبها.")
        amount_info = await conv.get_response()
        try:
            amount = float(amount_info.text)
            if amount <= 0 or amount > user_data["coins"]:
                await conv.send_message("- لا يمكنك سحب أكثر مما لديك من الرصيد.")
                return
            user_data["coins"] -= amount
            db.set(f"user_{user_id}", user_data)
            uname = f"@{event.sender.username}" if getattr(event.sender, "username", None) else "None"
            await bot.send_message(
                admin,
                f"• تم سحب الرصيد بنجاح من عضو:\n\n- ايديه: {user_id}\n- يوزره: {uname}\n- الرسالة: {cash_info.text}\n- مبلغ الرصيد المسحوب: {amount}",
                buttons=[[Button.inline("✅︙تاكيد عملية التحويل .", data=f"confirm_withdraw_{user_id}")]],
            )
            await conv.send_message(f"- تم سحب {amount} من رصيدك بنجاح.")
        except ValueError:
            await conv.send_message("- يجب إدخال رقم صحيح لكمية الرصيد.")


@bot.on(events.CallbackQuery(pattern=b"^confirm_withdraw_"))
async def confirm_withdraw(event):
    data = event.data.decode("utf-8")
    target_uid = int(data.split("_")[-1])
    await bot.send_message(target_uid, "- تم تحويل الرصيد بنجاح.")
    await event.edit("تم إرسال الرسالة للعضو بنجاح.")


@bot.on(events.CallbackQuery(pattern=b"^supper$"))
async def support_button(event):
    user_id = event.chat_id
    async with bot.conversation(user_id) as conv:
        await conv.send_message("ارسل رسالتك و سيتم الرد عليك من قبل الدعم بعد فتره من الزمن.", buttons=[Button.inline("رجوع", data="main")])
        response = await conv.get_response()
        user_info = await client.get_entity(user_id)
        username = f"@{user_info.username}" if user_info.username else "None"
        await bot.send_message(
            admin,
            f"رسالة جديدة من الدعم:\n\n"
            f"- اسم المستخدم: <a href='tg://user?id={user_id}'>{user_info.first_name}</a>\n"
            f"- معرف المستخدم: {username}\n"
            f"- ايدي المستخدم: {user_id}\n\n"
            f"الرسالة: {response.text}",
            parse_mode="html",
            buttons=[Button.inline("الرد على العضو", data=f"reply_{user_id}")],
        )
        await conv.send_message("تم إرسال رسالتك إلى الدعم، سيتم الرد عليك في أقرب وقت ممكن.")


@bot.on(events.CallbackQuery(pattern=b"^liscgh$"))
async def rules_button(event):
    if db.exists("rules_message"):
        rules_message = db.get("rules_message")
    else:
        rules_message = (
            "مرحباً عزيزي، يجب عليك الالتزام بالقوانين التالية:\n\n"
            "1. لا تنشر محتوى غير لائق.\n"
            "2. لا تستخدم البوت لأغراض غير قانونية.\n"
            "3. يجب عليك التحلي بالصبر والاحترام في التعامل مع الآخرين.\n"
            "4. في حالة وجود مشكلة، تواصل مع الدعم الفني."
        )
    await event.edit(rules_message, buttons=[Button.inline("رجوع", data="main")])


@bot.on(events.CallbackQuery(pattern=b"^edit_rules$"))
async def edit_rules_button(event):
    if not is_admin_user(event.chat_id):
        return
    async with bot.conversation(event.chat_id) as conv:
        await conv.send_message("الرجاء إرسال رسالة القوانين الجديدة.")
        response = await conv.get_response()
        db.set("rules_message", response.text)
        await conv.send_message("تم تحديث رسالة القوانين بنجاح.", buttons=[[Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")]])


# ==================== المعالج الشامل للأزرار ====================
@client.on(events.callbackquery.CallbackQuery())
async def start_lis(event):
    data = event.data.decode("utf-8")
    user_id = event.chat_id
    bans = db.get("bad_guys") if db.exists("bad_guys") else []
    global new_password

    # تجاهل الأزرار المعالجة بدوال مستقلة أعلاه
    if data in ("ajxjao", "ajxkho", "aksgl", "ajkofgl", "ajkcoingl", "bbvjls", "ssart", "supper", "liscgh", "edit_rules"):
        return
    if data.startswith(("reply_", "confirm_withdraw_")):
        return

    if data == "noop":
        await event.answer()
        return

    # التنقل بين صفحات الدول والتصفية
    if data.startswith("pg:"):
        await event.answer()
        parts = data.split(":")
        action = parts[1] if len(parts) > 1 else "buy"
        flt = parts[2] if len(parts) > 2 else "all"
        page = int(parts[3]) if len(parts) > 3 else 0
        countries = db.get("countries")
        nav_map = {
            "buy": ("countries", "main", "price", msgs["COUNTRY_LIST"]),
            "add": ("rig", "admin_panel", "price", "- اختر الدولة التي تريد اضافة الرقم بها"),
            "del_account": ("show", "admin_panel", "price", "- اختر الدولة التي تريد حذف رقم منها"),
            "del_country": ("delete", "admin_panel", "price", "- اختر الدولة التي تريد حذفها"),
            "change_price": ("chg", "admin_panel", "price", "- اختر الدولة التي تريد تغيير سعرها"),
            "change_sell_price": ("chs", "admin_panel", "sell_price", "- اختر الدولة التي تريد تغيير سعرها\n- سعر البيع هو السعر بجانب اسم الدولة"),
        }
        if action in nav_map:
            prefix, back_cb, field, title = nav_map[action]
            btns = build_countries_keyboard(countries, prefix, action, back_cb, page, flt, field)
            await event.edit(title, parse_mode="markdown", buttons=btns)
        return

    if data == "reload_countries" and is_admin_user(user_id):
        all_c = get_all_countries_list()
        db.set("countries", all_c)
        await event.answer(f"✅ تم تحميل {len(all_c)} دولة عربية وأجنبية بنجاح!", alert=True)
        return

    if data == "payment_settings" and is_admin_user(user_id):
        await event.answer()
        ps = db.get("payment_settings")
        await event.edit(
            f"**💳︙اعدادات الدفع الحالية**\n\n"
            f"⭐ سعر 1$ بنجوم تليجرام : **{ps['stars_per_usd']} ⭐**\n"
            f"🟡 معرف / محفظة بينانس : `{ps['binance_id']}`",
            buttons=[
                [Button.inline("⭐ تعديل سعر النجوم", data="set_stars_rate")],
                [Button.inline("🟡 تعديل معرف بينانس", data="set_binance_id")],
                [Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")],
            ],
        )
        return

    if data == "set_stars_rate" and is_admin_user(user_id):
        async with bot.conversation(user_id) as x:
            await x.send_message("⭐ أرسل عدد نجوم تليجرام التي تعادل 1$ (مثال: 50):")
            ch = await x.get_response()
            if not ch.text.isdigit() or int(ch.text) <= 0:
                await x.send_message("❌ أرسل عدد النجوم كرقم صحيح فقط.")
                return
            ps = db.get("payment_settings")
            ps["stars_per_usd"] = int(ch.text)
            db.set("payment_settings", ps)
            await x.send_message(f"✅ تم تحديث سعر النجوم: كل 1$ = {ch.text} ⭐", buttons=[[Button.inline("⦉ رجوع ⬅️ ⦊", data="payment_settings")]])
        return

    if data == "set_binance_id" and is_admin_user(user_id):
        async with bot.conversation(user_id) as x:
            await x.send_message("🟡 أرسل معرف Binance Pay ID أو عنوان محفظة USDT الجديد:")
            ch = await x.get_response()
            ps = db.get("payment_settings")
            ps["binance_id"] = ch.text.strip()
            db.set("payment_settings", ps)
            await x.send_message("✅ تم تحديث بيانات بينانس بنجاح.", buttons=[[Button.inline("⦉ رجوع ⬅️ ⦊", data="payment_settings")]])
        return

    if data.startswith("approve_pay_") and is_admin_user(user_id):
        parts = data.split("_")
        target_uid = int(parts[2])
        amt = float(parts[3])
        u = db.get(f"user_{target_uid}") if db.exists(f"user_{target_uid}") else {"coins": 0, "id": target_uid}
        u["coins"] = round(float(u["coins"]) + amt, 4)
        db.set(f"user_{target_uid}", u)
        await event.answer("✅ تم تأكيد الدفع وإضافة الرصيد.")
        await event.edit(f"✅ تم تأكيد شحن مبلغ **{amt} $** للمستخدم `{target_uid}` بنجاح.")
        await bot.send_message(target_uid, f"✅ **تم قبول طلب الشحن الخاص بك عبر بينانس!**\n\n💰 تم إضافة : **{amt} $**\n💳 رصيدك الحالي : **{u['coins']} $**")
        return

    if data.startswith("reject_pay_") and is_admin_user(user_id):
        target_uid = int(data.split("_")[2])
        await event.answer("❌ تم رفض الطلب.")
        await event.edit(f"❌ تم رفض طلب الشحن للمستخدم `{target_uid}`.")
        await bot.send_message(target_uid, "❌ عذراً، تم رفض طلب الشحن الخاص بك عبر بينانس. تأكد من صحة البيانات أو تواصل مع الدعم.")
        return

    if data == "bot_stats" and is_admin_user(user_id):
        await event.answer()
        users_count = len(list(db.keys("user_%")))
        acc_count = sum(len(db.get(k[0])) for k in db.keys("accounts_%"))
        countries_count = len(db.get("countries"))
        await event.edit(
            f"**📊︙إحصائيات البوت**\n\n"
            f"👥 عدد الأعضاء : **{users_count}**\n"
            f"📱 عدد الأرقام المتوفرة : **{acc_count}**\n"
            f"🌎 عدد الدول المضافة : **{countries_count}**",
            buttons=[[Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")]],
        )
        return

    if data == "broadcast" and is_admin_user(user_id):
        async with bot.conversation(user_id) as x:
            await x.send_message("📢 أرسل الآن نص الإذاعة لإرسالها إلى جميع أعضاء البوت:")
            msg = await x.get_response()
            sent = 0
            for uk in db.keys("user_%"):
                uid = int(str(uk[0]).replace("user_", ""))
                try:
                    await bot.send_message(uid, msg.text)
                    sent += 1
                except Exception:
                    pass
            await x.send_message(f"✅ تم إرسال الإذاعة إلى **{sent}** مستخدم.", buttons=[[Button.inline("⦉ رجوع ⬅️ ⦊", data="admin_panel")]])
        return

    if data == "change_sell_price":
        countries = db.get("countries")
        buttons = build_countries_keyboard(countries, "chs", "change_sell_price", "admin_panel", 0, "all", "sell_price")
        await event.edit("- اختر الدولة التي تريد تغيير سعرها\n- سعر البيع هو السعر بجانب اسم الدولة", parse_mode="markdown", buttons=buttons)
        return

    if data.startswith(("chs:", "chs_")):
        sep = ":" if data.startswith("chs:") else "_"
        parts = data.split(sep)
        calling_code = parts[1]
        c = find_country_by_code(calling_code)
        name = c["name"] if c else (parts[2] if len(parts) > 2 else calling_code)
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(f"- ارسل الان سعر البيع الجديد الذي تريد تعيينه لدولة {name}")
            ch = await x.get_response()
            try:
                price = float(ch.text)
            except ValueError:
                await x.send_message("- برجاء ارسل العدد ارقام او ارقام عشرية ")
                return
            countries = db.get("countries")
            for i in countries:
                if calling_code == i["calling_code"]:
                    i["sell_price"] = price
                    db.set("countries", countries)
                    await x.send_message(f"- تم تغيير سعر دولة {name} الي {price}")
                    return
            await x.send_message("- حدث خطأ اثناء تغيير سعر الخدمة ❌")
        return

    if data == "change_price":
        countries = db.get("countries")
        buttons = build_countries_keyboard(countries, "chg", "change_price", "admin_panel", 0, "all", "price")
        await event.edit("- اختر الدولة التي تريد تغيير سعرها", parse_mode="markdown", buttons=buttons)
        return

    if data.startswith(("chg:", "chg_")):
        sep = ":" if data.startswith("chg:") else "_"
        parts = data.split(sep)
        calling_code = parts[1]
        c = find_country_by_code(calling_code)
        name = c["name"] if c else (parts[2] if len(parts) > 2 else calling_code)
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(f"- ارسل الان السعر الجديد الذي تريد تعيينه لدولة {name}")
            ch = await x.get_response()
            try:
                price = float(ch.text)
            except ValueError:
                await x.send_message("- برجاء ارسل العدد ارقام او ارقام عشرية ")
                return
            countries = db.get("countries")
            for i in countries:
                if calling_code == i["calling_code"]:
                    i["price"] = price
                    db.set("countries", countries)
                    await x.send_message(f"- تم تغيير سعر دولة {name} الي {price}")
                    return
            await x.send_message("- حدث خطأ اثناء تغيير سعر الخدمة ❌")
        return

    if data == "add_force":
        async with bot.conversation(event.chat_id) as x:
            force = db.get("force")
            await x.send_message("- ارسل الان معرف او رابط قناة الاشتراك الاجباري.")
            ch = await x.get_response()
            channel = ch.text.replace("https://t.me/", "").replace("@", "").replace(" ", "")
            if channel in force:
                await x.send_message("- هذه القناة ضمن قنوات الاشتراك الاجباري بالفعل!.")
                return
            force.append(channel)
            db.set("force", force)
            await x.send_message("- تم حفظ قناة الاشتراك الاجباري بنجاح.")
        return

    if data == "del_force":
        async with bot.conversation(event.chat_id) as x:
            force = db.get("force")
            await x.send_message("- ارسل الان معرف او رابط قناة الاشتراك الاجباري لحذفها.")
            ch = await x.get_response()
            channel = ch.text.replace("https://t.me/", "").replace("@", "").replace(" ", "")
            if channel not in force:
                await x.send_message("- هذه القناة ليست ضمن قنوات الاشتراك الاجباري.")
                return
            force.remove(channel)
            db.set("force", force)
            await x.send_message("- تم حذف قناة الاشتراك الاجباري بنجاح.")
        return

    # فحص الاشتراك الإجباري والحظر
    missing_channel = await check_force_sub(user_id)
    if missing_channel:
        await event.edit(
            f"- عليك الاشتراك بقناة البوت اولاً لتتمكن من استخدامه.\n\n@{missing_channel}\n- إشترك ثم أرسل /start",
            buttons=[
                [Button.url("📢 اشترك في القناة", f"https://t.me/{missing_channel}")],
                [Button.inline("🔄 تحقق من الاشتراك", data="main")],
            ],
        )
        return

    if user_id in bans or str(user_id) in bans:
        return

    # ==================== قسم شحن الرصيد ====================
    if data == "deposit":
        await event.answer()
        coins = db.get(f"user_{user_id}")["coins"]
        await event.edit(
            msgs["DEPOSIT_MESSAGE"].format(coins),
            buttons=[
                [Button.inline("⭐ نجوم تليجرام (Telegram Stars)", data="pay_stars")],
                [Button.inline("🟡 بينانس (Binance Pay)", data="pay_binance")],
                [Button.inline("⦉ رجوع ⬅️ ⦊", data="main")],
            ],
        )
        return

    if data == "pay_stars":
        await event.answer()
        ps = db.get("payment_settings")
        rate = int(ps.get("stars_per_usd", 50))
        await event.edit(
            f"⭐ **شحن الرصيد عبر نجوم تليجرام**\n\n"
            f"💱 السعر الحالي : **1$ = {rate} ⭐**\n"
            f"⚡ يتم إضافة الرصيد تلقائياً وفورياً بعد الدفع.\n\n"
            f"**👇 اختر الباقة المناسبة أو أدخل مبلغاً مخصصاً :**",
            buttons=[
                [
                    Button.inline(f"1$ ({rate * 1} ⭐)", data="stars_buy_1"),
                    Button.inline(f"2$ ({rate * 2} ⭐)", data="stars_buy_2"),
                ],
                [
                    Button.inline(f"5$ ({rate * 5} ⭐)", data="stars_buy_5"),
                    Button.inline(f"10$ ({rate * 10} ⭐)", data="stars_buy_10"),
                ],
                [Button.inline("✏️ إدخال مبلغ مخصص ($)", data="stars_custom")],
                [Button.inline("⦉ رجوع ⬅️ ⦊", data="deposit")],
            ],
        )
        return

    if data.startswith("stars_buy_"):
        await event.answer()
        usd = float(data.replace("stars_buy_", ""))
        ps = db.get("payment_settings")
        rate = int(ps.get("stars_per_usd", 50))
        stars = int(math.ceil(usd * rate))
        bot_api("sendInvoice", {
            "chat_id": user_id,
            "title": f"شحن رصيد بقيمة {usd}$",
            "description": f"شحن رصيد في بوت الأرقام عبر نجوم تليجرام ({stars} ⭐)",
            "payload": f"stars_{user_id}_{usd}_{stars}",
            "provider_token": "",
            "currency": "XTR",
            "prices": [{"label": f"شحن {usd}$", "amount": stars}],
        })
        return

    if data == "stars_custom":
        async with bot.conversation(user_id) as x:
            await x.send_message("⭐ أرسل الآن المبلغ الذي تريد شحنه بالدولار (مثال: 3):")
            ch = await x.get_response()
            try:
                usd = float(ch.text)
                if usd <= 0:
                    raise ValueError()
            except ValueError:
                await x.send_message("❌ يرجى إرسال رقم صحيح للمبلغ بالدولار.")
                return
            ps = db.get("payment_settings")
            rate = int(ps.get("stars_per_usd", 50))
            stars = int(math.ceil(usd * rate))
            bot_api("sendInvoice", {
                "chat_id": user_id,
                "title": f"شحن رصيد بقيمة {usd}$",
                "description": f"شحن رصيد في بوت الأرقام عبر نجوم تليجرام ({stars} ⭐)",
                "payload": f"stars_{user_id}_{usd}_{stars}",
                "provider_token": "",
                "currency": "XTR",
                "prices": [{"label": f"شحن {usd}$", "amount": stars}],
            })
        return

    if data == "pay_binance":
        await event.answer()
        ps = db.get("payment_settings")
        bid = ps.get("binance_id", "لم يتم التعيين")
        await event.edit(
            f"🟡 **شحن الرصيد عبر بينانس (Binance Pay / USDT)**\n\n"
            f"💳 معرف الدفع / المحفظة :\n`{bid}`\n\n"
            f"📌 قم بتحويل المبلغ المطلوب ثم اضغط على زر إرسال الإثبات أدناه:",
            buttons=[
                [Button.inline("✅ لقد قمت بالتحويل - إرسال الإثبات", data="binance_proof")],
                [Button.inline("⦉ رجوع ⬅️ ⦊", data="deposit")],
            ],
        )
        return

    if data == "binance_proof":
        async with bot.conversation(user_id) as x:
            await x.send_message("💰 أرسل الآن المبلغ الذي قمت بتحويله بالدولار (USDT):")
            amt_msg = await x.get_response()
            try:
                amt = float(amt_msg.text)
                if amt <= 0:
                    raise ValueError()
            except ValueError:
                await x.send_message("❌ يرجى إرسال مبلغ صحيح بالدولار.")
                return
            await x.send_message("📎 أرسل الآن رقم العملية (TxID / Order ID) الخاص بالتحويل:")
            tx_msg = await x.get_response()
            uinfo = await client.get_entity(user_id)
            uname = f"@{uinfo.username}" if uinfo.username else "None"
            await bot.send_message(
                admin,
                f"🟡 **طلب شحن جديد عبر بينانس (Binance)**\n\n"
                f"👤 العضو : {uinfo.first_name} ({uname})\n"
                f"🆔 الايدي : `{user_id}`\n"
                f"💰 المبلغ المطلوب : **{amt} $**\n"
                f"🧾 رقم العملية : `{tx_msg.text.strip()}`",
                buttons=[
                    [
                        Button.inline("✅ تأكيد وإضافة الرصيد", data=f"approve_pay_{user_id}_{amt}"),
                        Button.inline("❌ رفض الطلب", data=f"reject_pay_{user_id}"),
                    ]
                ],
            )
            await x.send_message("✅ تم إرسال طلب الشحن للإدارة بنجاح، سيتم مراجعته وإضافة الرصيد خلال دقائق.")
        return

    # ==================== البيع والشراء والتحويل وإدارة الأرقام ====================
    if data == "sell":
        await event.edit("`- برجاء الانتظار ...`")
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("• ارسل الان رقم الهاتف الذي تريد بيعه مع رمز الدولة \n• مثال: \n+20466133155")
            ch = await x.get_response()
            phone_number = ch.text.replace("+", "").replace(" ", "")
            if "+" not in ch.text:
                await x.send_message("- ارسل رقم الهاتف بشكل صحيح مع +")
            else:
                countries = db.get("countries")
                for code in countries:
                    cc_clean = code["calling_code"].rstrip("CK")
                    if ch.text.startswith(cc_clean):
                        name = code["name"]
                        sell_price = code["sell_price"]
                        message = f"**- معلومات مهمة قبل اتمام عملية البيع ⚠️**\n\n- الحساب : {ch.text}\n- الدولة : {name}\n- سعر البيع : {sell_price}$\n\n**- هل تريد متابعة عملية البيع ؟**"
                        buttons = [
                            [
                                Button.inline("الغاء ❌", data="back"),
                                Button.inline("متابعة ✅", data=f"next_sell:+{phone_number}"),
                            ]
                        ]
                        await event.reply(message, buttons=buttons)
                        return
                await x.send_message("- عذراً، لا يمكنك بيع ارقام لهذه الدولة لانها غير متاحة في البوت")
        return

    if data.startswith("next_sell:"):
        await event.edit("`- برجاء الانتظار ...`")
        async with bot.conversation(event.chat_id) as x:
            phone_number = data.split(":")[1]
            countries = db.get("countries")
            for code in countries:
                cc_clean = code["calling_code"].rstrip("CK")
                if phone_number.startswith(cc_clean):
                    calling_code = code["calling_code"]
                    sell_price = code["sell_price"]
                    app = TelegramClient(StringSession(), api_id=API_ID, api_hash=API_HASH)
                    await app.connect()
                    try:
                        await app.send_code_request(phone_number)
                    except ApiIdInvalidError:
                        await x.send_message("ʏᴏᴜʀ **ᴀᴩɪ_ɪᴅ** ᴀɴᴅ **ᴀᴩɪ_ʜᴀsʜ** ᴄᴏᴍʙɪɴᴀᴛɪᴏɴ ᴅᴏᴇsɴ'ᴛ ᴍᴀᴛᴄʜ ᴡɪᴛʜ ᴛᴇʟᴇɢʀᴀᴍ ᴀᴩᴩs sʏsᴛᴇᴍ.")
                        return
                    except PhoneNumberInvalidError:
                        await x.send_message("ᴛʜᴇ **ᴩʜᴏɴᴇ_ɴᴜᴍʙᴇʀ** ʏᴏᴜ'ᴠᴇ sᴇɴᴛ ᴅᴏᴇsɴ'ᴛ ʙᴇʟᴏɴɢ ᴛᴏ ᴀɴʏ ᴛᴇʟᴇɢʀᴀᴍ ᴀᴄᴄᴏᴜɴᴛ.")
                        return
                    await x.send_message("- تم ارسال كود التحقق الخاص بك علي حسابك علي تليجرام.\n\n- ارسل الكود بالتنسيق التالي : 1 2 3 4 5")
                    txt = await x.get_response()
                    otp = txt.text.replace(" ", "")
                    try:
                        await app.sign_in(phone_number, otp, password=None)
                        string_session = app.session.save()
                        acc_data = {"phone_number": phone_number.replace("+", ""), "two-step": "لا يوجد", "session": string_session}
                        accounts = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
                        accounts.append(acc_data)
                        db.set(f"accounts_{calling_code}", accounts)
                        try:
                            session = MangSession.TELETHON_TO_PYROGRAM(string_session)
                            await enable_password(session, new_password)
                        except Exception as a:
                            print(a)
                        await event.reply(
                            f"**• تم التحقق من صحة الكود ✅**\n\n- الان الخطوة التالية هي تسجيل الخروج من جميع جلسات الحساب ماعدا جلسة البوت الاساسية، ثم اضغط زر تحقق\n\n**- بعد اكتمال التحقق ستحصل على مبلغ قدره {sell_price}$** 〽️",
                            buttons=[[Button.inline("تحقق ✅", data=f"check:{phone_number.replace('+', '')}:{calling_code}")]],
                        )
                    except PhoneCodeInvalidError:
                        await x.send_message("ᴛʜᴇ ᴏᴛᴩ ʏᴏᴜ'ᴠᴇ sᴇɴᴛ ɪs **ᴡʀᴏɴɢ.**")
                    except PhoneCodeExpiredError:
                        await x.send_message("ᴛʜᴇ ᴏᴛᴩ ʏᴏᴜ'ᴠᴇ sᴇɴᴛ ɪs **ᴇxᴩɪʀᴇᴅ.**")
                    except SessionPasswordNeededError:
                        await x.send_message("- ارسل رمز التحقق بخطوتين الخاص بحسابك")
                        txt = await x.get_response()
                        password = txt.text
                        try:
                            await app.sign_in(password=password)
                        except PasswordHashInvalidError:
                            await x.send_message("ᴛʜᴇ ᴩᴀssᴡᴏʀᴅ ʏᴏᴜ'ᴠᴇ sᴇɴᴛ ɪs ᴡʀᴏɴɢ.")
                            return
                        string_session = app.session.save()
                        acc_data = {"phone_number": phone_number.replace("+", ""), "two-step": password, "session": string_session}
                        accounts = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
                        accounts.append(acc_data)
                        db.set(f"accounts_{calling_code}", accounts)
                        try:
                            session = MangSession.TELETHON_TO_PYROGRAM(string_session)
                            await change_password(session, password, new_password)
                        except Exception:
                            pass
                        await event.reply(
                            f"**• تم التحقق من صحة الكود ✅**\n\n- الان الخطوة التالية هي تسجيل الخروج من جميع جلسات الحساب ماعدا جلسة البوت الاساسية، ثم اضغط زر تحقق\n\n**- بعد اكتمال التحقق ستحصل على مبلغ قدره {sell_price}$** 〽️",
                            buttons=[[Button.inline("تحقق ✅", data=f"check:{phone_number.replace('+', '')}:{calling_code}")]],
                        )
                    return
        return

    if data.startswith("check:"):
        await event.edit("`- برجاء الانتظار ...`")
        async with bot.conversation(event.chat_id) as x:
            parts = data.split(":")
            phone_number = parts[1].replace("+", "")
            calling_code = parts[2]
            c = find_country_by_code(calling_code)
            if c:
                name = c["name"]
                sell_price = c["sell_price"]
                accounts = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
                for i in accounts:
                    if i["phone_number"].replace("+", "") == phone_number:
                        xx = await count_ses(i["session"])
                        if not isinstance(xx, list):
                            await x.send_message(f"• حدث خطا ما رجاء اعادة تسجيل الرقم مرة اخرى\n\n{xx}")
                            return
                        if len(xx) == 1:
                            user = db.get(f"user_{user_id}")
                            user["coins"] += float(sell_price)
                            db.set(f"user_{user_id}", user)
                            await x.send_message(f"**• تم اجتياز عملية التحقق بنجاح ✅**\n\n- الحساب : {phone_number}\n- الدولة : {name}\n\n**• تم اضافة مبلغ {sell_price}$ الي رصيد حسابك.**")
                            await client.send_message(admin, f"**- قام المستخدم {user_id}**👤\n\n- باضافة حساب الي البوت.\n- الرقم : {phone_number}\n- السعر : {sell_price}\n- الدولة : {name}")
                        else:
                            bm = "".join(f"• {d}\n" for d in xx)
                            xxx = (
                                f"**• فشل في اكمال عملية التحقق ❌**\n\n"
                                f"- مازالت هناك بعض الجلسات يجب تسجيل الخروج منها.\n\n{bm}\n"
                                f"**- تذكر قم بحذف جميع الجلسات ماعدا جلسة البوت ثم اضغط تحقق** ⚠️"
                            )
                            await x.send_message(xxx, buttons=[[Button.inline("تحقق ✅", data=f"check:{phone_number}:{calling_code}")]])
                        return
        return

    if data == "set_trust_channel":
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("- ارسل معرف او رابط قناة اثباتات التسليم.")
            ch = await x.get_response()
            channel = ch.text.replace("https://t.me/", "").replace("@", "").replace(" ", "")
            try:
                await client.send_message(channel, "- تم تفعيل قناة اثباتات التسليم بنجاح ✅")
            except Exception:
                await x.send_message("- حدث خطأ ❌، تأكد من رفع البوت ادمن في قناتك مع صلاحية ارسال الرسائل")
                return
            await x.send_message("- تم تفعيل قناة اثباتات التسليم بنجاح ✅")
            db.set("trust_channel", channel)
        return

    if data == "transfer":
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(msgs["TRANSFER_MESSAGE"])
            iii = await x.get_response()
            try:
                tid = int(iii.text)
            except ValueError:
                return await x.send_message("- ارسل ايدي المستخدم بشكل صحيح!.")
            if user_id == tid:
                return await x.send_message("- لا يمكنك تحويل الرصيد لنفسك!.")
            if not db.exists(f"user_{tid}"):
                return await x.send_message("- هذا المستخدم غير موجود ضمن بياناتنا!.")
            less = db.get("transfer_minimum") if db.exists("transfer_minimum") else 5
            await x.send_message(f"**• حسنا قم بإرسال الرصيد الذي تود تحويله ♻**\n\n- أدنى حد للتحويل {less} $")
            cou = await x.get_response()
            try:
                count = float(cou.text)
            except ValueError:
                return await x.send_message("- ارسل الرصيد بشكل صحيح في صورة ارقام او ارقام عشرية!.")
            info = db.get(f"user_{user_id}")
            fee = 0.02 * count
            total = count + fee
            if info["coins"] < total:
                return await x.send_message("- رصيد غير كافٍ لتحويل هذا القدر من الرصيد!.")
            if less > total:
                return await x.send_message(f"- الحد الادني لتحويل الرصيد هو {less} $!.")
            info["coins"] -= total
            db.set(f"user_{user_id}", info)
            acc = db.get(f"user_{tid}")
            acc["coins"] += count
            db.set(f"user_{tid}", acc)
            await client.send_message(tid, f"**- تم استلام مبلغ من الرصيد 📥**\n\n- قدره : {count} $\n- من : `{user_id}`")
            await x.send_message(f"**- تم ارسال مبلغ من الرصيد 📤**\n\n- قدره : {count} $\n- الي : `{tid}`")
            await client.send_message(admin, f"**• تمت عملية تحويل رصيد ♻️**\n\n- من : `{user_id}`\n- إلي : `{tid}`\n- المبلغ : {count}$\n\n**• عمولة التحويل : {fee}$**")
        return

    if data == "add_coins":
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("- ارسل الان ايدي الشخص الذي تريد اضافة رصيد له.")
            uid_msg = await x.get_response()
            if not db.exists(f"user_{uid_msg.text}"):
                return await x.send_message("- هذا المستخدم لم ينضم الي البوت بعد.")
            info = db.get(f"user_{uid_msg.text}")
            await x.send_message(f"- المستخدم : {uid_msg.text}\n- رصيده : {info['coins']} $\n\n- ارسل الان عدد الرصيد الذي تريد اضافته المستخدم")
            count = await x.get_response()
            try:
                info["coins"] += float(count.text)
            except ValueError:
                return await x.send_message("- ارسل عدد الرصيد ارقام او ارقام عشرية فقط.")
            db.set(f"user_{uid_msg.text}", info)
            await x.send_message(f"- تم اضافة الرصيد بنجاح.✅\n\n- رصيده الان : {info['coins']} $")
            await client.send_message(int(uid_msg.text), f"- تم اضافة {count.text}$ الي رصيدك. ✅\n\n- رصيدك الحالي : {info['coins']} $")
        return

    if data == "del_coins":
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("- ارسل الان ايدي الشخص الذي تريد خصم رصيد منه.")
            uid_msg = await x.get_response()
            if not db.exists(f"user_{uid_msg.text}"):
                return await x.send_message("- هذا المستخدم لم ينضم الي البوت بعد.")
            info = db.get(f"user_{uid_msg.text}")
            await x.send_message(f"- المستخدم : {uid_msg.text}\n- رصيده : {info['coins']} $\n\n- ارسل الان عدد الرصيد الذي تريد خصمه من المستخدم")
            count = await x.get_response()
            try:
                info["coins"] -= float(count.text)
            except ValueError:
                return await x.send_message("- ارسل عدد الرصيد ارقام او ارقام عشرية فقط.")
            db.set(f"user_{uid_msg.text}", info)
            await x.send_message(f"- تم خصم الرصيد بنجاح.\n- رصيده الان : {info['coins']} $")
        return

    if data == "ban":
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("- ارسل الان ايدي الشخص الذي تريد حظره من استخدام البوت.")
            uid_msg = await x.get_response()
            if not uid_msg.text.isdigit():
                return await x.send_message("- ارسل ايدي المستخدم بشكل صحيح.")
            bans = db.get("bad_guys") if db.exists("bad_guys") else []
            if uid_msg.text in bans:
                return await x.send_message("- هذا المستخدم محظور من البوت بالفعل!.")
            bans.append(uid_msg.text)
            db.set("bad_guys", bans)
            await x.send_message("- تم حظر المستخدم من إستخدام البوت.")
        return

    if data == "unban":
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("- ارسل الان ايدي الشخص الذي تريد رفع حظره من استخدام البوت.")
            uid_msg = await x.get_response()
            if not uid_msg.text.isdigit():
                return await x.send_message("- ارسل ايدي المستخدم بشكل صحيح.")
            bans = db.get("bad_guys") if db.exists("bad_guys") else []
            if uid_msg.text not in bans:
                return await x.send_message("- هذا المستخدم غير محظور من البوت بالفعل!.")
            bans.remove(uid_msg.text)
            db.set("bad_guys", bans)
            await x.send_message("- تم رفع حظر المستخدم من إستخدام البوت.")
        return

    if data == "all_of_number":
        count = sum(len(db.get(i[0])) for i in db.keys("accounts_%"))
        return await event.answer(f"- إجمالي ارقام البوت المسجلة : {count}.", alert=True)

    if data == "main":
        coins = db.get(f"user_{user_id}")["coins"]
        await event.edit(msgs["START_MESSAGE"].format(event.chat_id, coins), parse_mode="markdown", buttons=get_user_buttons())
        return

    if data == "admin_panel":
        await event.edit(msgs["ADMIN_MESSAGE"], buttons=get_admin_keyboard())
        return

    if data in ("buy", "back"):
        countries = db.get("countries")
        buttons = build_countries_keyboard(countries, "countries", "buy", "main", 0, "all", "price")
        await event.edit(msgs["COUNTRY_LIST"], parse_mode="markdown", buttons=buttons)
        return

    if data == "del_account":
        countries = db.get("countries")
        buttons = build_countries_keyboard(countries, "show", "del_account", "admin_panel", 0, "all", "price")
        await event.edit("- اختر الدولة التي تريد حذف رقم منها", parse_mode="markdown", buttons=buttons)
        return

    if data.startswith(("show:", "show_")):
        sep = ":" if data.startswith("show:") else "_"
        parts = data.split(sep)
        calling_code = parts[1]
        c = find_country_by_code(calling_code)
        name = c["name"] if c else (parts[2] if len(parts) > 2 else calling_code)
        accounts = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        if not accounts:
            return await event.answer("- لا توجد أي حسابات في هذه الدولة.", alert=True)
        buttons = [[Button.inline(f"{idx}: +{i['phone_number']}", data=f"v:{i['phone_number']}:{calling_code}")] for idx, i in enumerate(accounts, 1)]
        buttons.append([Button.inline("رجوع ↩️", data="del_account")])
        await event.edit(f"- اليك قائمة الحسابات المسجلة لدولة : {name}", parse_mode="markdown", buttons=buttons)
        return

    if data.startswith("v:"):
        parts = data.split(":")
        phone_number = parts[1]
        calling_code = parts[2]
        info = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        text = ""
        for i in info:
            if i["phone_number"] == phone_number:
                text = f"- الحساب : `+{i['phone_number']}`\n- كلمة السر : `{i['two-step']}`\n\n**• اختر من الازرار ما تود فعله بهذه الحساب**"
                break
        keyboard = [
            [Button.inline("الحصول علي الكود", data=f"get:{phone_number}:{calling_code}")],
            [Button.inline(f"+{phone_number} | Delete ❌", data=f"del:{phone_number}:{calling_code}")],
            [Button.inline("رجوع ↩️", data=f"show:{calling_code}")],
        ]
        await event.edit(text, parse_mode="markdown", buttons=keyboard)
        return

    if data.startswith("del:"):
        parts = data.split(":")
        phone_number = parts[1]
        calling_code = parts[2]
        await event.edit(
            f"- الرقم : `+{phone_number}`\n\n**- هل انت متاكد من حذف الرقم ؟**",
            parse_mode="markdown",
            buttons=[
                [
                    Button.inline("رجوع ↩️", data=f"v:{phone_number}:{calling_code}"),
                    Button.inline("حذف ❌", data=f"del_done:{phone_number}:{calling_code}"),
                ]
            ],
        )
        return

    if data.startswith("del_done:"):
        parts = data.split(":")
        phone_number = parts[1]
        calling_code = parts[2]
        c = find_country_by_code(calling_code)
        name = c["name"] if c else calling_code
        kb = [[Button.inline("رجوع ↩️", data="admin_panel")]]
        info = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        for i in info:
            if i["phone_number"] == phone_number:
                info.remove(i)
                db.set(f"accounts_{calling_code}", info)
                await event.edit(f"- تم حذف الرقم `+{phone_number}` من قائمة الارقام المسجلة في دولة {name}✅", parse_mode="markdown", buttons=kb)
                return
        await event.edit(f"- فشل حذف الرقم `+{phone_number}` من قائمة الارقام المسجلة في دولة {name} ❌", parse_mode="markdown", buttons=kb)
        return

    if data == "add":
        countries = db.get("countries")
        buttons = build_countries_keyboard(countries, "rig", "add", "main", 0, "all", "price")
        await event.edit("- اختر الدولة التي تريد اضافة الرقم بها", parse_mode="markdown", buttons=buttons)
        return

    if data.startswith(("rig:", "rig_")):
        sep = ":" if data.startswith("rig:") else "_"
        parts = data.split(sep)
        calling_code = parts[1]
        c = find_country_by_code(calling_code)
        name = c["name"] if c else (parts[2] if len(parts) > 2 else calling_code)
        async with bot.conversation(event.chat_id) as x:
            await x.send_message(f"- ارسل الان رقم حساب التليجرام مع رمز النداء لاضافته الي قائمة حسابات دولة {name}")
            txt = await x.get_response()
            phone_number = txt.text.replace("+", "").replace(" ", "")
            app = TelegramClient(StringSession(), api_id=API_ID, api_hash=API_HASH)
            await app.connect()
            try:
                await app.send_code_request(phone_number)
            except ApiIdInvalidError:
                await x.send_message("ʏᴏᴜʀ **ᴀᴩɪ_ɪᴅ** ᴀɴᴅ **ᴀᴩɪ_ʜᴀsʜ** ᴄᴏᴍʙɪɴᴀᴛɪᴏɴ ᴅᴏᴇsɴ'ᴛ ᴍᴀᴛᴄʜ ᴡɪᴛʜ ᴛᴇʟᴇɢʀᴀᴍ ᴀᴩᴩs sʏsᴛᴇᴍ.")
                return
            except PhoneNumberInvalidError:
                await x.send_message("ᴛʜᴇ **ᴩʜᴏɴᴇ_ɴᴜᴍʙᴇʀ** ʏᴏᴜ'ᴠᴇ sᴇɴᴛ ᴅᴏᴇsɴ'ᴛ ʙᴇʟᴏɴɢ ᴛᴏ ᴀɴʏ ᴛᴇʟᴇɢʀᴀᴍ ᴀᴄᴄᴏᴜɴᴛ.")
                return
            await x.send_message("- تم ارسال كود التحقق الخاص بك علي حسابك علي تليجرام.\n\n- ارسل الكود بالتنسيق التالي : 1 2 3 4 5")
            txt = await x.get_response()
            otp = txt.text.replace(" ", "")
            try:
                await app.sign_in(phone_number, otp, password=None)
                string_session = app.session.save()
                acc_data = {"phone_number": phone_number, "two-step": "AmmarKing", "session": string_session}
                accounts = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
                accounts.append(acc_data)
                db.set(f"accounts_{calling_code}", accounts)
                await x.send_message(f"- تم اضافة الحساب الي قائمة الحسابات لدولة {name}\n- عدد ارقام هذه الدولة : {len(accounts)}\n\n- الرقم جاهز الان للبيع ✅")
            except PhoneCodeInvalidError:
                await x.send_message("ᴛʜᴇ ᴏᴛᴩ ʏᴏᴜ'ᴠᴇ sᴇɴᴛ ɪs **ᴡʀᴏɴɢ.**")
            except PhoneCodeExpiredError:
                await x.send_message("ᴛʜᴇ ᴏᴛᴩ ʏᴏᴜ'ᴠᴇ sᴇɴᴛ ɪs **ᴇxᴩɪʀᴇᴅ.**")
            except SessionPasswordNeededError:
                await x.send_message("- ارسل رمز التحقق بخطوتين الخاص بحسابك")
                txt = await x.get_response()
                password = txt.text
                try:
                    await app.sign_in(password=password)
                except PasswordHashInvalidError:
                    await x.send_message("ᴛʜᴇ ᴩᴀssᴡᴏʀᴅ ʏᴏᴜ'ᴠᴇ sᴇɴᴛ ɪs ᴡʀᴏɴɢ.")
                    return
                string_session = app.session.save()
                acc_data = {"phone_number": phone_number, "two-step": password, "session": string_session}
                accounts = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
                accounts.append(acc_data)
                db.set(f"accounts_{calling_code}", accounts)
                await x.send_message(f"- تم اضافة الحساب الي قائمة الحسابات لدولة {name}\n- عدد ارقام هذه الدولة : {len(accounts)}\n\n- الرقم جاهز الان للبيع ✅")
        return

    if data == "zip_all":
        try:
            shutil.make_archive("database", "zip", "./database")
            with open("database.zip", "rb") as zip_file:
                await client.send_file(user_id, zip_file, attributes=[DocumentAttributeFilename(file_name="database.zip")])
            os.remove("database.zip")
        except Exception as a:
            print(a)
        return

    if data.startswith("get:"):
        parts = data.split(":")
        phone_number = parts[1]
        calling_code = parts[2]
        c = find_country_by_code(calling_code)
        name = c["name"] if c else (parts[3] if len(parts) > 3 else calling_code)
        price = c["price"] if c else (parts[4] if len(parts) > 4 else "0")
        info = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        keyboard = [[Button.inline("رجوع ↩️", data="main")]]
        for i in info:
            if i["phone_number"] == phone_number:
                code = await get_code(i["session"])
                try:
                    int(code)
                    text = f"الحساب : `+{i['phone_number']}`\nتحقق بخطوتين : `{i['two-step']}`\n✅ الكود : `{code}`\n\nتم ايجاد الكود، سيتم ايقاف الاتصال بالحساب"
                    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    me = await client.get_me()
                    keyboards = [[KeyboardButtonUrl("شراء حساب تليجرام", url=f"https://t.me/{me.username}")]]
                    if db.exists("trust_channel"):
                        await client.send_message(
                            db.get("trust_channel"),
                            msgs["TRUST_MESSAGE"].format(name, f"{phone_number}"[:8], price, f"{user_id}"[:8], code, current_time),
                            buttons=keyboards,
                            parse_mode="markdown",
                        )
                    info.remove(i)
                    db.set(f"accounts_{calling_code}", info)
                except Exception as a:
                    print(a)
                    text = f"الحساب : `+{i['phone_number']}`\nتحقق بخطوتين : `{i['two-step']}`\n❌ الكود : `{code}`\n\nلم يتم ايجاد الكود."
                await bot.send_message(event.chat_id, text, buttons=keyboard)
                return
        return

    if data == "add_country":
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("- ارسل الان الدولة مع العلم الخاص بها مثال:\n- مصر 🇪🇬")
            name = await x.get_response()
            await x.send_message(f"- ارسل الان رمز النداء الخاص بدولة {name.text} متبوع بـ + مثال\n: +20")
            calling_code = await x.get_response()
            await x.send_message("- ارسل الان سعر الرقم لهذه الدولة بعملة الـ $")
            price = await x.get_response()
            try:
                float(price.text)
            except ValueError:
                await x.send_message("- رجاء ارسل رقم فقط، اعد تسجيل الدولة")
                return
            await x.send_message(f"- ارسل الان سعر بيع الارقام لدولة {name.text}")
            sell_price = await x.get_response()
            countries = db.get("countries")
            countries.append({
                "name": name.text,
                "calling_code": calling_code.text,
                "price": price.text,
                "sell_price": sell_price.text,
                "region": "foreign",
            })
            db.set("countries", countries)
            await x.send_message(f"- تم حفظ الدولة بنجاح ✅\n- عدد الدول المضافة : {len(countries)}")
        return

    if data == "del_country":
        countries = db.get("countries")
        buttons = build_countries_keyboard(countries, "delete", "del_country", "main", 0, "all", "price")
        await event.edit("- اختر الدولة التي تريد حذفها", parse_mode="markdown", buttons=buttons)
        return

    if data.startswith(("delete:", "delete_")):
        sep = ":" if data.startswith("delete:") else "_"
        calling_code = data.split(sep)[1]
        countries = db.get("countries")
        buttons = [[Button.inline("رجوع ↩️", data="del_country")]]
        for c in countries:
            if c["calling_code"] == calling_code:
                countries.remove(c)
                db.set("countries", countries)
                await event.edit("- تم حذف الدولة بنجاح ✅", parse_mode="markdown", buttons=buttons)
                return
        await event.edit("- فشل حذف الدولة ❌", parse_mode="markdown", buttons=buttons)
        return

    if data.startswith(("countries:", "countries_")):
        sep = ":" if data.startswith("countries:") else "_"
        parts = data.split(sep)
        calling_code = parts[1]
        c = find_country_by_code(calling_code)
        name = c["name"] if c else (parts[2] if len(parts) > 2 else calling_code)
        price = c["price"] if c else (parts[3] if len(parts) > 3 else "0")
        coins = db.get(f"user_{user_id}")["coins"]
        if float(coins) < float(price):
            return await event.answer("- رصيدك لا يكفي لشراء اي ارقام من هذه الدولة.", alert=True)
        accounts = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        if not accounts:
            return await event.answer("- لا توجد أي حسابات في هذه الدولة.", alert=True)
        keyboard = [
            [
                Button.inline("الغاء ❌", data="back"),
                Button.inline("تأكيد ✅", data=f"buy:{calling_code}"),
            ]
        ]
        await event.edit(msgs["BUY_MESSAGE"].format(name, price), parse_mode="markdown", buttons=keyboard)
        return

    if data.startswith(("buy:", "buy_")):
        sep = ":" if data.startswith("buy:") else "_"
        parts = data.split(sep)
        calling_code = parts[1]
        c = find_country_by_code(calling_code)
        price = c["price"] if c else (parts[3] if len(parts) > 3 else "0")
        acc = db.get(f"user_{user_id}")
        if float(acc["coins"]) < float(price):
            return await event.answer("- رصيدك لا يكفي.", alert=True)
        info = db.get(f"accounts_{calling_code}") if db.exists(f"accounts_{calling_code}") else []
        if not info:
            return await event.answer("- لا توجد حسابات متاحة حالياً.", alert=True)
        acc["coins"] -= float(price)
        db.set(f"user_{user_id}", acc)
        i = random.choice(info)
        text = f"- الحساب : `+{i['phone_number']}`\n- تحقق بخطوتين : `{i['two-step']}`\n\n**• قم بتطلب الحصول علي الكود اولا ثم اضغط علي الزر ادناه**"
        await event.edit(text, buttons=[[Button.inline("الحصول علي الكود", data=f"get:{i['phone_number']}:{calling_code}")]])
        return

    if data == "add_admin":
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("- ارسل الان ايدي الادمن الذي تريد رفعه")
            name = await x.get_response()
            if not name.text.isdigit():
                return await x.send_message("- ارسل الايدي ارقام فقط")
            aid = int(name.text)
            admins = [int(a) for a in db.get("admins")]
            if aid in admins:
                return await x.send_message("- العضو ادمن بالفعل ❌")
            admins.append(aid)
            db.set("admins", admins)
            await x.send_message("- تم اضافة العضو ادمن بنجاح ✅")
        return

    if data == "del_admin":
        async with bot.conversation(event.chat_id) as x:
            await x.send_message("- ارسل الان ايدي الادمن الذي تريد حذفه")
            name = await x.get_response()
            if not name.text.isdigit():
                return await x.send_message("- ارسل الايدي ارقام فقط")
            aid = int(name.text)
            admins = [int(a) for a in db.get("admins")]
            if aid not in admins:
                return await x.send_message("- العضو ليس ادمن بالبوت ❌")
            admins.remove(aid)
            db.set("admins", admins)
            await x.send_message("- تم ازالة العضو من الادمن بنجاح ✅")
        return


async def count_ses(session):
    try:
        app = TelegramClient(StringSession(session), api_id=API_ID, api_hash=API_HASH)
        await app.connect()
        try:
            await app(functions.auth.ResetAuthorizationsRequest())
        except Exception:
            pass
        unauthorized_attempts = await app(GetAuthorizationsRequest())
        return [i.device_model for i in unauthorized_attempts.authorizations]
    except Exception as a:
        print(str(a))
        return str(a)


if __name__ == "__main__":
    print(f"Bot @{bot_username} is running...")
    client.run_until_disconnected()
