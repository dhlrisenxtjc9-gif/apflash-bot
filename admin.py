# -*- coding: utf-8 -*-
"""
Asees Telegram Bot - admin.py
تحويل كامل من admin.php إلى Python 3 دون تغيير المنطق أو النصوص.
"""
import json
import random
import re

from control import (
    API_KEY_5SIM,
    API_KEY_SMS_MAN,
    API_KEY_SUPER,
    CHANNEL_ADMIN,
    BotContext,
    bot,
    ensure_dict,
    get_nested,
    is_numeric,
    list_get,
    php_shuffle_substr,
    safe_get,
    to_float,
    to_int,
    write_text,
)


def handle(ctx: BotContext) -> bool:
    if not ctx.update:
        return False

    channel = CHANNEL_ADMIN
    cid = ctx.chat_id_str
    chat_id = ctx.chat_id
    message_id = ctx.message_id
    message = ctx.message
    text = ctx.text
    data = ctx.data
    ex = ctx.ex
    a = (text or "").split("\n")

    home = [[{"text": "القائمة الرئيسية", "callback_data": "home"}]]
    cancel = [[{"text": "إلغاء ❌", "callback_data": "home"}]]

    mode = get_nested(ctx.info, cid, "mode")

    if text == "/setRev":
        bot("sendMessage", {
            "chat_id": chat_id,
            "text": "💯 أرسل عدد نقاط الرابط ( ارقام فقط ) \n ❌ للإلغاء أرسل /cancel",
        })
        ensure_dict(ctx.info, cid)["mode"] = "setRev"
        ctx.save_info()
        return True

    if mode == "setRev":
        if text != "/cancel":
            if text and re.match(r"^[0-9]+$", text):
                bot("sendMessage", {
                    "chat_id": chat_id,
                    "text": f"✅ تم تعيين نقاط الدعوة إلى {text} نقطة",
                })
                ensure_dict(ctx.info, cid)["mode"] = None
                ctx.info["revral"] = text
                ctx.save_info()
                return True
            else:
                bot("sendMessage", {
                    "chat_id": chat_id,
                    "text": "☄️ ارسل ارقاما فقط ، للإلغاء /cancel",
                })
                return True
        else:
            bot("sendMessage", {
                "chat_id": chat_id,
                "text": "☑️ تم الإلغاء",
            })
            ensure_dict(ctx.info, cid)["mode"] = None
            ctx.save_info()
            return True

    if text == "/start":
        b1_raw = safe_get(f"http://api2.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}&action=getBalance")
        b2_raw = safe_get(f"http://api.sms-man.com/stubs/handler_api.php?api_key={API_KEY_SMS_MAN}&action=getBalance")
        balance = list_get(b1_raw.split(":"), 1, "")
        balance2 = list_get(b2_raw.split(":"), 1, "")
        ctx.send(
            f"\n🪗 - اهلا وسهلا مطوري بوت بيرمو  🖤.\n\n"
            f"☑️ - هذة هي قائمة التحكم الخاصه بالبوت 💁🏻.\n"
            f"♻️ لتعيين عدد نقاط الرابط قم بإرسال الأمر التالي /setRev\n"
            f"💯 نقاط الدعوة حاليا هي {ctx.set_coin_url} 💸\n",
            [
                [{"text": "اضافه دولة ✔", "callback_data": "addnum"},
                 {"text": "حذف دولة ❌", "callback_data": "delcon"}],
                [{"text": "اضافه رقم جاهز ☎️", "callback_data": "make_ready"},
                 {"text": "حذف رقم جاهز ❌", "callback_data": "del_ready"}],
                [{"text": "اضافة رصيد 💲", "callback_data": "addpoint"},
                 {"text": "خصم رصيد 💱", "callback_data": "delpoint"}],
                [{"text": "⌯ اضافة وكيل⭐️.", "callback_data": "add_wak"},
                 {"text": "⌯ حذف وكيل💥.", "callback_data": "del_wak"}],
                [{"text": "اضافة مورد 📮", "callback_data": "add_operator"},
                 {"text": "احذف مورد ✖", "callback_data": "del_operator"}],
                [{"text": "⌯ اضافات عروض⭐️.", "callback_data": "add_offer"},
                 {"text": "⌯ حدف  العروض 💥.", "callback_data": "del_offer"}],
                [{"text": "اضافه كرت 🛄", "callback_data": "make_card"}],
                [{"text": " تقييد عضو 🔧", "callback_data": "unban"},
                 {"text": "فك تقييد عضو 🔧", "callback_data": "unban"}],
                [{"text": "اذاعه", "callback_data": "sha"},
                 {"text": "اذاعه بالتوجيه", "callback_data": "shar"}],
                [{"text": "اضافة نسبة 💯", "callback_data": "add-n"}],
                [{"text": f"{ctx.stat} البوت", "callback_data": "changeState"}],
                [{"text": f"رصيدك 5sim: {balance}", "callback_data": " l"},
                 {"text": f"رصيدك man : {balance2}", "callback_data": " l"}],
            ],
        )
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        return True

    elif data == "home":
        b1_raw = safe_get(f"http://api2.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}&action=getBalance")
        b2_raw = safe_get(f"http://api.sms-man.com/stubs/handler_api.php?api_key={API_KEY_SMS_MAN}&action=getBalance")
        balance = list_get(b1_raw.split(":"), 1, "")
        balance2 = list_get(b2_raw.split(":"), 1, "")
        ctx.edit(
            "اهلا وسهلا بك عزيزي المطورالاوامر امامك اختر ماتريد",
            [
                [{"text": "اضافه دولة ✔", "callback_data": "addnum"},
                 {"text": "حذف دولة ❌", "callback_data": "delcon"}],
                [{"text": "اضافه رقم جاهز ☎️", "callback_data": "make_ready"}],
                [{"text": "حذف رقم جاهز ❌", "callback_data": "del_ready"}],
                [{"text": "اضافه كرت 🛄", "callback_data": "make_card"}],
                [{"text": "فك تقييد عضو 🔧", "callback_data": "unban"}],
                [{"text": "اضافة رصيد 💲", "callback_data": "addpoint"},
                 {"text": "خصم رصيد 💱", "callback_data": "delpoint"}],
                [{"text": "اضافة نسبة 💯", "callback_data": "add-n"}],
                [{"text": "اضافة مورد 📮", "callback_data": "add_operator"},
                 {"text": "احذف مورد ✖", "callback_data": "del_operator"}],
                [{"text": "⌯ اضافات عروض⭐️.", "callback_data": "add_offer"},
                 {"text": "⌯ حدف  العروض 💥.", "callback_data": "del_offer"}],
                [{"text": "⌯ اضافة وكيل⭐️.", "callback_data": "add_wak"},
                 {"text": "⌯ حذف وكيل💥.", "callback_data": "del_wak"}],
                [{"text": f"{ctx.stat} البوت", "callback_data": "changeState"}],
                [{"text": f"رصيدك 5sim: {balance}", "callback_data": " l"}],
                [{"text": f"رصيدك man : {balance2}", "callback_data": " l"}],
            ],
        )
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        return True

    elif data == "delcon":
        ctx.edit("\nارسل مفتاح الدوله المراد حذفها\n")
        ensure_dict(ctx.info, cid)["mode"] = "delcon"
        ctx.save_info()
        return True

    elif text is not None and mode == "delcon":
        num_dict = ensure_dict(ctx.numbers, "num")
        if text in num_dict:
            ctx.send("تم حذف دوله " + str(get_nested(num_dict, text, "name", default="")))
            del num_dict[text]
            ctx.save_numbers()
        else:
            ctx.send("هذه الدوله غير موجوده")
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        return True

    elif data == "sha":
        ctx.edit("\nارسل ما تريد ارساله للجميع\n")
        ensure_dict(ctx.info, cid)["mode"] = "sha"
        ctx.save_info()
        return True

    elif message and mode == "sha":
        ctx.send("تمت الاذاعه")
        for member_id in ctx.members:
            bot("copyMessage", {
                "chat_id": member_id,
                "from_chat_id": chat_id,
                "message_id": message.get("message_id"),
            })
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        return True

    elif data == "shar":
        ctx.edit("\nارسل ما تريد تحويله للجميع\n")
        ensure_dict(ctx.info, cid)["mode"] = "shar"
        ctx.save_info()
        return True

    elif message and mode == "shar":
        ctx.send("تمت التحويل")
        for member_id in ctx.members:
            bot("forwardMessage", {
                "chat_id": member_id,
                "from_chat_id": chat_id,
                "message_id": message.get("message_id"),
            })
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        return True

    elif data == "add_wak":
        ctx.edit(
            "\n🪗 - مرحبا بك عزيزي المطور بقسم الوكلاء لضافه وكيل جديد يرجئ ارسال حقوق حساب الوكيل ليتم اضافتة.👇🏻\n"
            "اسم الوكيل\n"
            "ايدي حسابه\n"
            "يوزر الوكيل\n"
            "كمثال \n"
            "بوت بيرمو.\n"
            "1302618546\n"
            "@dsjnk1001\n"
        )
        ensure_dict(ctx.info, cid)["mode"] = "add_wak"
        ctx.save_info()
        return True

    elif len(a) >= 3 and mode == "add_wak":
        ctx.send("تم حفظ الوكيل")
        wak_d = ensure_dict(ctx.numbers, "wak")
        ensure_dict(wak_d, a[1])["name"] = a[0]
        ensure_dict(wak_d, a[1])["user"] = a[2].replace("@", "")
        ids = wak_d.get("ids")
        if not isinstance(ids, list):
            ids = []
        ids.append(a[1])
        wak_d["ids"] = ids
        ctx.save_numbers()
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        return True

    elif data == "del_wak":
        ctx.edit("\nقم بارسال ايدي الوكيل المراد حذفه\n")
        ensure_dict(ctx.info, cid)["mode"] = "del_wak"
        ctx.save_info()
        return True

    elif text and re.search(r"[0-9]+", text) and mode == "del_wak":
        ctx.send("تم حذف الوكيل")
        wak_d = ensure_dict(ctx.numbers, "wak")
        wak_d.pop(text, None)
        ids = wak_d.get("ids")
        if isinstance(ids, list):
            wak_d["ids"] = [x for x in ids if str(x) != str(text)]
        ctx.save_numbers()
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        return True

    elif data == "changeState":
        new_state = "ايقاف" if ctx.stat == "تشغيل" else "تشغيل"
        write_text("stat.txt", new_state)
        ctx.edit(
            "تم تشغيل البوت" if ctx.stat == "تشغيل" else "تم ايقاف البوت",
            [[{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}]],
        )
        ensure_dict(ctx.info, cid)["mode"] = "addnum"
        ctx.save_info()
        return True

    elif data == "addnum":
        ctx.edit(
            "إرسل إسم أو رقم الدولة حسب ما هو في الموقع  لمعرفة الرموز اضغط على الزر أدناه",
            [
                [{"text": "دول 5sim", "callback_data": "5sim"}],
                [{"text": "دول sms-man", "callback_data": "sms-man"}],
                [{"text": "دول super", "callback_data": "vak"}],
            ],
        )
        ensure_dict(ctx.info, cid)["mode"] = "addprice"
        ctx.save_info()
        return True

    elif text and re.search(r"[0-9]+", text) and mode == "addprice":
        ctx.send("حسنا عزيزي قم بإرسال سعر الرقم")
        ensure_dict(ctx.numbers, cid)["name"] = text
        ctx.save_numbers()
        ensure_dict(ctx.info, cid)["mode"] = "addnum"
        ctx.save_info()
        return True

    elif text and re.search(r"[A-Za-z0-9]+", text) and mode == "addnum":
        ctx.send(
            "حسنا عزيزي اختر القارة 🚩",
            [
                [{"text": "آسياء 🏁", "callback_data": "con#Asia"}],
                [{"text": "افريقيا 🏴", "callback_data": "con#Africa"}],
                [{"text": "أوروبا 🚩", "callback_data": "con#Erub"}],
                [{"text": "أمريكا 🏳", "callback_data": "con#Amrica"}],
            ],
        )
        ensure_dict(ctx.numbers, cid)["price"] = text
        ctx.save_numbers()
        ensure_dict(ctx.info, cid)["mode"] = "addcon"
        ctx.save_info()
        return True

    elif list_get(ex, 0) == "con" and re.search(r"[A-Za-z]+", list_get(ex, 1, "")) and mode == "addcon":
        ctx.edit(
            "حسنا عزيزي قم باختيار السيرفر 💻",
            [
                [{"text": "5sim 🔴", "callback_data": "ser#5sim"}],
                [{"text": "Sms-Man 🔵", "callback_data": "ser#man"}],
                [{"text": "super ⚪", "callback_data": "ser#super"}],
            ],
        )
        ensure_dict(ctx.numbers, cid)["con"] = ex[1]
        ctx.save_numbers()
        ensure_dict(ctx.info, cid)["mode"] = "addser"
        ctx.save_info()
        return True

    elif list_get(ex, 0) == "ser" and re.search(r"[A-Za-z0-9]+", list_get(ex, 1, "")) and mode == "addser":
        ctx.edit(
            "حسنا قم بإرسال مفتاح الدولة مثال :-\n اليمن ( 967 )",
            [[{"text": "مفاتيح الدول 🚩", "callback_data": "countrys"}]],
        )
        ensure_dict(ctx.numbers, cid)["ser"] = ex[1]
        ctx.save_numbers()
        ensure_dict(ctx.info, cid)["mode"] = "addkey"
        ctx.save_info()
        return True

    elif text and re.search(r"[0-9]+", text) and mode == "addkey":
        ctx.send("تم الحفظ ✔", home)
        tmp = ensure_dict(ctx.numbers, cid)
        entry = ensure_dict(ctx.numbers, "num", text)
        entry["con"] = tmp.get("con")
        entry["price"] = tmp.get("price")
        ser_list = entry.get("ser")
        if not isinstance(ser_list, list):
            ser_list = []
        if tmp.get("ser") not in ser_list:
            ser_list.append(tmp.get("ser"))
        entry["ser"] = ser_list
        if tmp.get("ser") == "5sim":
            entry["site-name"] = tmp.get("name")
        ctx.save_numbers()
        ensure_dict(ctx.info, cid).pop("mode", None)
        ctx.save_info()
        return True

    elif data == "add_offer":
        ctx.edit("ارسل اسم الدوله")
        ensure_dict(ctx.info, cid)["mode"] = "add_offer"
        ctx.save_info()
        return True

    elif len(a) >= 2 and re.search(r"[A-Za-z0-9]+", a[1]) and mode == "add_offer":
        ctx.send(
            "حسنا عزيزي اختر البرنامج 🚩",
            [
                [{"text": "-  واتساب . 🌧", "callback_data": "con#wa#whatsapp"}],
                [
                    {"text": "-  تيليجرام . ☂", "callback_data": "con#tg#telegram"},
                    {"text": "-  فيسبوك . 🚀", "callback_data": "con#fb#facebook"},
                ],
                [
                    {"text": "- إيمو . 💥", "callback_data": "con#im#imo"},
                    {"text": "- جوجل .  💫", "callback_data": "con#go#google"},
                ],
                [
                    {"text": "-  انستقرام . ⛱", "callback_data": "con#ig#instagram"},
                    {"text": "-  تويتر . 🧳", "callback_data": "con#tw#twitter"},
                ],
                [
                    {"text": "-  يلاشات . ☄", "callback_data": "con#yl#yalla"},
                    {"text": "-  فايبر . 💫", "callback_data": "con#fa#viber"},
                ],
                [{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}],
            ],
        )
        tmp = ensure_dict(ctx.numbers, cid)
        tmp["name"] = a[0]
        tmp["name2"] = a[1]
        ctx.save_numbers()
        ensure_dict(ctx.info, cid)["mode"] = "addcon2"
        ctx.save_info()
        return True

    elif list_get(ex, 0) == "con" and re.search(r"[A-Za-z]+", list_get(ex, 1, "")) and mode == "addcon2":
        ctx.edit(
            "حسنا عزيزي قم باختيار السيرفر 💻",
            [
                [{"text": "5sim 🔴", "callback_data": "ser#5sim"}],
                [{"text": "Sms-Man 🔵", "callback_data": "ser#man"}],
                [{"text": "Vak ⚪", "callback_data": "ser#vak"}],
            ],
        )
        ensure_dict(ctx.numbers, cid)["con"] = f"{ex[1]}#{list_get(ex, 2, '')}"
        ctx.save_numbers()
        ensure_dict(ctx.info, cid)["mode"] = "addser2"
        ctx.save_info()
        return True

    elif list_get(ex, 0) == "ser" and re.search(r"[A-Za-z0-9]+", list_get(ex, 1, "")) and mode == "addser2":
        ctx.edit(
            "حسنا قم بإرسال مفتاح الدولة مثال :-\n اليمن ( 967 )",
            [[{"text": "مفاتيح الدول 🚩", "callback_data": "countrys"}]],
        )
        ensure_dict(ctx.numbers, cid)["ser"] = ex[1]
        ctx.save_numbers()
        ensure_dict(ctx.info, cid)["mode"] = "addkey2"
        ctx.save_info()
        return True

    elif text and re.search(r"[0-9]+", text) and mode == "addkey2":
        ctx.send("قم بارسال السعر", home)
        ensure_dict(ctx.numbers, cid)["key"] = text
        ctx.save_numbers()
        ensure_dict(ctx.info, cid)["mode"] = "addprice"
        ctx.save_info()
        return True

    elif list_get(ex, 0) == "send":
        ctx.edit("ارسل رسالتك الآن", home)
        ensure_dict(ctx.info, cid)["mode"] = "id"
        ensure_dict(ctx.info, cid)["mid"] = list_get(ex, 2, "")
        ensure_dict(ctx.info, cid)["idmem"] = list_get(ex, 1, "")
        ctx.save_info()
        return True

    elif message and str(chat_id) == str(ctx.admin) and mode == "id":
        idmem = get_nested(ctx.info, cid, "idmem")
        mid = get_nested(ctx.info, cid, "mid")
        bot("sendmessage", {
            "chat_id": idmem,
            "text": "تم الرد على رسالتك الرد 👇👇",
            "reply_to_message_id": mid,
        })
        bot("copymessage", {
            "chat_id": idmem,
            "message_id": message_id,
            "from_chat_id": ctx.admin,
            "reply_to_message_id": mid,
        })
        return True

    elif data == "unban":
        ctx.edit("ارسل آيدي العضو", home)
        ensure_dict(ctx.info, cid)["mode"] = "ok"
        ctx.save_info()
        return True

    elif text and re.search(r"\d+", text) and mode == "ok":
        ctx.send("تم الغاء التقييد بنجاح ✅", home)
        ensure_dict(ctx.info, text).pop("check", None)
        ctx.save_info()
        ensure_dict(ctx.readynumber, text).pop("buy", None)
        ctx.save_ready()
        return True

    elif data == "make_card":
        ctx.edit("قم بارسال فئة الكرت ", home)
        ensure_dict(ctx.info, cid)["mode"] = "make_code"
        ctx.save_info()
        return True

    elif text and mode == "make_code":
        ctx.send("قم بإرسال الكمية")
        ensure_dict(ctx.info, cid)["price"] = to_int(text)
        ensure_dict(ctx.info, cid)["mode"] = "amount"
        ctx.save_info()
        return True

    elif text and mode == "amount":
        ctx.send("جاري الانشاء....")
        ensure_dict(ctx.info, cid)["amount"] = to_int(text)
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        ctx.send("تم الانشاء")
        ctx.send(
            f"تم انشاء {ctx.info.get('amount', '')} بطاقة وبسعر{ctx.info.get('price', '')}"
            " يمكنك الآن تنويه المستخدمين لشراء بطائق من متجر كروت الشحن",
            home,
        )
        codes = php_shuffle_substr("abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMNOBQRSTUVWXYZ", 1, 10)
        card = ensure_dict(ctx.numbers, "cards", codes)
        card["price"] = ctx.info[cid]["price"]
        card["amount"] = ctx.info[cid]["amount"]
        ctx.save_numbers()
        return True

    elif data == "make_ready":
        ctx.edit(
            "\n🌷 اضف الرقم بالشكل التالي\n"
            "💢 الاسم :-\n"
            "💯 السعر :-\n"
            "⁉️ الحالة :-\n"
            "⚠️ ملاحظة :-\n"
            "🌷 الرقم :-\n"
            "♻ الكود :-\n",
            home,
        )
        ensure_dict(ctx.info, cid)["mode"] = "ready"
        ctx.save_info()
        return True

    elif text and mode == "ready":
        explode = text.split("\n")
        if len(explode) >= 5:
            country = explode[0]
            price = explode[1]
            now = explode[2]
            what = explode[3]
            number = explode[4]
            num = (number[:-4] if len(number) > 4 else "") + "••••"
            code = explode[5] if len(explode) > 5 else ""
            pk = str(random.randint(1, 100980077))
            entry = ensure_dict(ctx.readynumber, "ready", pk)
            entry["country"] = country
            entry["price"] = price
            entry["now"] = now
            entry["what"] = what
            entry["number"] = number
            entry["code"] = code
            ctx.save_ready()
            ctx.sendd(
                channel,
                f"\n\n☑ ¦ تم إضافه رقم جاهز لقسم الأرقام الجاهزة🍁\n\n"
                f"🌏 ¦ الدولة:\xa0 {country}\n"
                f"💰 ¦ السعر: {price}\n"
                f"☎️ ¦\xa0 الرقم:\xa0 {num}\n"
                f"🌀 ¦ الحالة: {now}\n",
                [[{"text": "⏮ ⁞ إضغط هنا لشراء الرقم. ☑️", "url": f"https://t.me/{ctx.bot_username}?start=buy#{pk}"}]],
            )
            ctx.send(
                f"*تم إضافة رقم جديد الى قسم الأرقام الجاهزة بنجاح! ✅\n\n"
                f"🏴 الدولة: {country}\n"
                f"💸 السعر: ₽ {price}\n"
                f"📞 الرقم: {num}\n"
                f"✨ الحالة: {now}\n"
                f"💳 كود السلعة  {pk} *\n",
                home,
            )
            ensure_dict(ctx.info, cid)["mode"] = None
            ctx.save_info()
        return True

    elif data == "del_ready":
        keyboard_rows = [[
            {"text": "حذف السلعة ⛔", "callback_data": "no"},
            {"text": "السعـــر💲", "callback_data": "no"},
            {"text": "الدولة 🏴", "callback_data": "no"},
        ]]
        ready_map = ctx.readynumber.get("ready", {})
        if isinstance(ready_map, dict):
            for k, nhh in ready_map.items():
                if not isinstance(nhh, dict):
                    continue
                con = nhh.get("country", "")
                price = nhh.get("price", "")
                keyboard_rows.append([
                    {"text": f"{k}", "callback_data": f"del#{k}"},
                    {"text": f"{price}.00₽", "callback_data": "no"},
                    {"text": f"{con}", "callback_data": "no"},
                ])
        keyboard_rows.append([
            {"text": "تحديث الصفحة 🔂", "callback_data": "readynumbers"},
            {"text": "القائمة الرئيسية 🏡", "callback_data": "home"},
        ])
        bot("EditMessageText", {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": "\nاختر الدولة الذي تريد حذفها ❌\n",
            "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
        })
        return True

    elif list_get(ex, 0) == "del":
        ctx.edit("تم حذف السلعة بنجاح ✔", home)
        ready_map = ensure_dict(ctx.readynumber, "ready")
        ready_map.pop(list_get(ex, 1, ""), None)
        ctx.save_ready()
        return True

    elif data == "addpoint":
        ctx.edit("قم بإرسال إيميل الشخص المراد إرسال النقاط له", cancel)
        ensure_dict(ctx.info, cid)["mode"] = "sendpoint"
        ctx.save_info()
        return True

    elif text and re.match(r"^[A-Za-z0-9\.]*@*[A-Za-z]+\.[A-Za-z]+$", text) and mode == "sendpoint":
        ensure_dict(ctx.info, cid)["mode"] = "sendpoint"
        ensure_dict(ctx.info, cid)["email"] = text
        ctx.save_info()
        ctx.send("قم باسال الرصيد الذي تريد اضافته", cancel)
        return True

    elif text and re.search(r"\d+", text) and mode == "sendpoint":
        if is_numeric(text):
            email = get_nested(ctx.info, cid, "email", default="")
            donor = get_nested(ctx.check, email, "idd")
            receive = get_nested(ctx.refral, str(donor), "ref")
            idrec = get_nested(ctx.check, receive, "idd")
            amount = to_float(text)
            cur = to_float(get_nested(ctx.point, "members", email, "point", default=0))
            ensure_dict(ctx.point, "members", email)["point"] = cur + amount
            ctx.save_point()
            if receive is not None:
                rec_pts = to_float(get_nested(ctx.point, "members", receive, "point", default=0))
                if rec_pts >= 50:
                    ensure_dict(ctx.point, "members", receive)["point"] = rec_pts + 0.1 * amount
                    ctx.save_point()
            ensure_dict(ctx.info, cid)["mode"] = None
            ctx.save_info()
            ctx.send(" اكتملت عملية الشحن بنجاح ✔", home)
            ctx.sendd(
                donor,
                f"☑️ تم إعادة شحن حسابك بـ مبلغ  {text} روبل\n"
                f" ↩️ رصيدك الأن : {ctx.point['members'][email]['point']} روبل",
            )
            if idrec:
                ctx.sendd(idrec, "🎊 مفاجأه  \n 💡 لقد قام أحد فريقك بشحن حسابة وربحت  روبل 💰")
            ensure_dict(ctx.info, cid).pop("email", None)
            ensure_dict(ctx.info, cid).pop("mode", None)
            ctx.save_info()
        else:
            ctx.send("قم بارسال قيمة رقمية وليس نص ", home)
        return True

    elif data == "delpoint":
        ctx.edit("قم بإرسال إيميل الشخص المراد خصم النقاط منه", cancel)
        ensure_dict(ctx.info, cid)["mode"] = "delpoint"
        ctx.save_info()
        return True

    elif text and re.match(r"^[A-Za-z0-9\.]*@*[A-Za-z]+\.[A-Za-z]+$", text) and mode == "delpoint":
        ensure_dict(ctx.info, cid)["mode"] = "delpoint2"
        ensure_dict(ctx.info, cid)["email"] = text
        ctx.save_info()
        ctx.send("قم باسال الرصيد الذي تريد خصمه", cancel)
        return True

    elif text and re.search(r"\d+", text) and mode == "delpoint2":
        if is_numeric(text):
            email = get_nested(ctx.info, cid, "email", default="")
            donor = get_nested(ctx.check, email, "idd")
            amount = to_float(text)
            cur = to_float(get_nested(ctx.point, "members", email, "point", default=0))
            ensure_dict(ctx.point, "members", email)["point"] = cur - amount
            ctx.save_point()
            ensure_dict(ctx.info, cid)["mode"] = None
            ctx.save_info()
            ctx.send("تم الخصم", home)
            ctx.sendd(
                donor,
                f"☑️ تم خصم رصيد من حسابك مبلغ  {text} روبل\n"
                f" ↩️ رصيدك الأن : {ctx.point['members'][email]['point']} روبل",
            )
            ensure_dict(ctx.info, cid).pop("email", None)
            ensure_dict(ctx.info, cid).pop("mode", None)
            ctx.save_info()
        else:
            ctx.send("قم بارسال قيمة رقمية وليس نص ", home)
        return True

    elif data == "getcodes":
        result = ""
        nums = ctx.numbers.get("numbers", {})
        if isinstance(nums, dict):
            for code, num in nums.items():
                if isinstance(num, dict):
                    result += f"{num.get('name', '')} [ <code> {code}</code><br/>]"
        ctx.edit(result, home)
        return True

    elif data == "add_operator":
        ctx.edit("قم بارسل اسم وقيمة المورد بالطريقة التالية\n`مورد 1\nvirt1`\n\n", cancel)
        ensure_dict(ctx.info, cid)["mode"] = "op"
        ctx.save_info()
        return True

    elif text and mode == "op":
        pk = str(random.randint(1, 100980077))
        exx = text.split("\n")
        if len(exx) >= 2 and re.search(r"[A-Za-z]", exx[1]):
            ctx.send(f"تم الحفظ \n اسم المورد {exx[0]} \n الكود : `{pk}`", home)
            op = ensure_dict(ctx.info, "operator", pk)
            op["name"] = exx[0]
            op["val"] = exx[1]
            ctx.save_info()
            ensure_dict(ctx.info, cid).pop("mode", None)
            ctx.save_info()
        return True

    elif data == "del_operator":
        keyboard_rows = [[
            {"text": "اسم المورد ♨️", "callback_data": "hello"},
            {"text": "القيمة 🛑", "callback_data": "hmm"},
        ]]
        operators = ctx.info.get("operator", {})
        if isinstance(operators, dict):
            for k, v in operators.items():
                if isinstance(v, dict):
                    name = v.get("name", "")
                    keyboard_rows.append([
                        {"text": f"{name}", "callback_data": "hello"},
                        {"text": "", "callback_data": f"delope#{k}"},
                    ])
        bot("editmessagetext", {
            "chat_id": chat_id,
            "text": "اختر المورد الذي تريد حذفه 🗑",
            "message_id": message_id,
            "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
        })
        return True

    elif list_get(ex, 0) == "delope":
        ensure_dict(ctx.info, "operator").pop(list_get(ex, 1, ""), None)
        ctx.save_info()
        ctx.edit("تم الحذف بنجاح ✔")
        return True

    elif text and re.search(r"[0-9]", text) and mode == "del_op":
        if get_nested(ctx.info, "operator", text, "name") is not None:
            op = ensure_dict(ctx.info, "operator", text)
            op.pop("name", None)
            op.pop("val", None)
            ensure_dict(ctx.info, cid).pop("mode", None)
            ctx.save_info()
            ctx.send("تم الحذف")
        else:
            ctx.send("المورد الذي قمت بارسالة غير موجود", home)
        return True

    elif data == "add-n":
        ctx.edit("ارسل النسبة التي تريد اضافتها الآن", cancel)
        ensure_dict(ctx.info, cid)["mode"] = "hmm"
        ctx.save_info()
        return True

    elif is_numeric(text) and mode == "hmm":
        val = to_float(text)
        if 1 <= val < 99:
            ctx.send("تم حفظ النسبة بنجاح✔")
            ctx.info["nesbah"] = text
            ensure_dict(ctx.info, cid).pop("mode", None)
            ctx.save_info()
        else:
            ctx.send("الرجال ادخال رقم اقل من 100")
        return True

    elif list_get(ex, 0) == "deloffer":
        ctx.edit("تم الحذف")
        ensure_dict(ctx.numbers, "offers").pop(list_get(ex, 1, ""), None)
        ctx.save_numbers()
        return True

    elif data == "del_offer":
        keyboard_rows = [[
            {"text": "🌎 ⌯ الدولة.", "callback_data": "hello"},
            {"text": "⏬ ⌯ البرنامج.", "callback_data": "hmm"},
            {"text": "💰⌯ السعر.", "callback_data": "Alwalidee"},
        ]]
        offers = ctx.numbers.get("offers", {})
        if isinstance(offers, dict):
            for k, val in offers.items():
                if not isinstance(val, dict):
                    continue
                con = str(val.get("con", ""))
                name = val.get("name", "")
                price = val.get("price", "")
                app_label = list_get(con.split("#"), 1, "")
                keyboard_rows.append([
                    {"text": str(name), "callback_data": f"deloffer#{k}"},
                    {"text": app_label, "callback_data": f"deloffer#{k}"},
                    {"text": str(price), "callback_data": f"deloffer#{k}"},
                ])
        keyboard_rows.append([{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}])
        bot("editmessagetext", {
            "chat_id": chat_id,
            "text": "⏬ - قائمة العروض المتوفرة بالبوت. ☑️",
            "message_id": message_id,
            "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
        })
        return True

    return False
