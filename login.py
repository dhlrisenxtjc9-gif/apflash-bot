# -*- coding: utf-8 -*-
"""
Asees Telegram Bot - login.py
تحويل كامل من login.php إلى Python 3 دون تغيير المنطق أو النصوص.
"""
import json
import random
import re

from control import (
    API_KEY_SMS_MAN,
    BotContext,
    bot,
    decrypt,
    encrypt,
    ensure_dict,
    get_nested,
    jello_append,
    keys,
    list_get,
    php_shuffle_substr,
    safe_get_json,
    to_float,
)


def handle(ctx: BotContext) -> bool:
    cid = ctx.chat_id_str
    chat_id = ctx.chat_id
    message_id = ctx.message_id
    text = ctx.text
    data = ctx.data
    fname = ctx.fname
    ex = ctx.ex
    tex = (text or "").split(" ")
    hom = [[{"text": "إلغاء ⛔", "callback_data": "settings"}]]
    backk = [[{"text": "رجوع ⏯", "callback_data": "settings"}]]
    home = [[{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}]]

    stop = get_nested(ctx.info, cid, "stop")
    mode = get_nested(ctx.info, cid, "mode")

    if data == "login_pannel":
        ensure_dict(ctx.info, "members", cid)["mode"] = None
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        ctx.edit(
            f"\xa0\n"
            f"🥇 •  هلاً بك عزيزي [{fname}](tg://user?id={chat_id})\n\n"
            f"🎗 •\xa0 في بوت تانجرو الأفضل في التليجرام. \n"
            f"💎\xa0•\xa0 يقوما البوت بتوفير أرقام وهمية لأكثر من 180 دولة\xa0 ولتفعيل برامج التواصل الإجتماعي مثل واتساب، فيسبوك..الخ ورشق جميع السويشال ميدميا.. انستجرام.. تيليجرام.. تويتر.. الخ.. وبأفضل الأسعار ✅\n\n"
            f"🛍️\xa0 • أسعار رخيصة، توفر ممتاز، دعم متواجد، خدمة سريعة ☑️.\n"
            f"\xa0\xa0\xa0\xa0\xa0\xa0\xa0\xa0\xa0\xa0\xa0\xa0\xa0\xa0\xa0 مــع تانجرو\n"
            f"🎖 •\xa0 اتقان - سرعة - اسعار منافسه\n",
            [
                [
                    {"text": "☑️ ⌯ تسجيل الدخول.", "callback_data": "login"},
                    {"text": "♻️ ⌯ إنشاء حساب.", "callback_data": "creatacount"},
                ],
                [
                    {"text": "📊 ⌯ الإحصائيات.", "callback_data": "botstatic"},
                    {"text": "❓⌯ التعليمات.", "callback_data": "infouse"},
                ],
                [
                    {"text": "⁞ قناة البوت📡", "url": "t.me/SIM5SC"},
                    {"text": "🙅🏽‍♂⌯ الادارة.", "url": "t.me/dsjnk1001"},
                ],
                [
                    {"text": "📮 ⌯ تواصل معنا.", "callback_data": "help"},
                ],
            ],
        )
        return True

    elif data == "creatacount":
        passwd = random.randint(1, 100000)
        if get_nested(ctx.check, cid, "mail") is None:
            ensure_dict(ctx.info, cid)["check"] = passwd
            ctx.save_info()
            keyboard = keys("", ctx.key)
            bot("editmessagetext", {
                "chat_id": chat_id,
                "message_id": message_id,
                "text": (
                    f"⭕️ للأمان \n"
                    f"🔆 | سيتم التحقق من أنك لست روبوت\n"
                    f"🔑 | قم بإدخال كلمة المرور التالية :- \n\n"
                    f"🗝 * {passwd} * 🗝"
                ),
                "parse_mode": "markdown",
                "reply_markup": keyboard,
            })
        else:
            ctx.answer("لقد قمت بانشاء حساب مسبقا")
        return True

    elif list_get(ex, 0) == "ok" and stop is None:
        co = list_get(ex, 1, "") + list_get(ex, 2, "")
        passwd = get_nested(ctx.info, cid, "check", default="")
        if list_get(ex, 1) == "-----":
            co = ""
        keyboard = keys(co, ctx.key)
        bot("editmessagetext", {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": (
                f"⭕️ للأمان \n"
                f"🔆 | سيتم التحقق من أنك لست روبوت\n"
                f"🔑 | قم بإدخال كلمة المرور التالية :- \n\n"
                f"🗝 * {passwd} * 🗝"
            ),
            "parse_mode": "markdown",
            "reply_markup": keyboard,
        })
        return True

    elif data and re.search(r"(del)#(\d+)", data) and stop is None:
        res = re.search(r"(del)#(\d+)", data)
        passwd = get_nested(ctx.info, cid, "check", default="")
        result = res.group(2)[:-1] if res else ""
        keyboard = keys(result, ctx.key)
        bot("editmessagetext", {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": (
                f"⭕️ للأمان \n"
                f"🔆 | سيتم التحقق من أنك لست روبوت\n"
                f"🔑 | قم بإدخال كلمة المرور التالية :- \n \n"
                f"🗝 * {passwd} * 🗝"
            ),
            "reply_markup": keyboard,
        })
        return True

    elif data and re.search(r"(true)#(\d+)", data) and stop is None:
        m = re.search(r"(true)#(\d+)", data)
        password = random.randint(1, 100000)
        email = php_shuffle_substr("0123456789ABCDEFGHIJKLMNOBQRSTUVWXYZ", 1, 8) + "@sms.net"
        if m and str(m.group(2)) == str(get_nested(ctx.info, cid, "check")):
            ctx.edit(
                f"تم التحقق بنحاح ✅\n"
                f"وتم إنشاء الحساب ❇️\n\n"
                f"🅿️ | البربد الألكتروني : *{email}*\n"
                f"🔑 | كلمة المرور  : *{password}*\n\n"
                f"🛑 ملاحظة يمكنك تغيير كلمة المرور بأي وقت",
                [[{"text": "¦ تسجيل الدخول ♻️", "callback_data": "home"}]],
            )
            ensure_dict(ctx.info, cid).pop("check", None)
            ensure_dict(ctx.info, cid).pop("mode", None)
            ctx.save_info()
            ensure_dict(ctx.check, cid)["mail"] = email
            ensure_dict(ctx.check, cid)["pass"] = password
            ensure_dict(ctx.check, email)["idd"] = chat_id
            ctx.save_check()
        else:
            ctx.answer("خطأ يرجى المحاولة مجددا ☹")
        return True

    elif data == "login":
        email = get_nested(ctx.check, cid, "mail")
        if email is not None:
            ctx.edit(
                "🗝 | يمكنك تسجيل الدخول عبر حسابك\n\n"
                "🔘 | اضغط على تسجيل الدخول ✅",
                [
                    [{"text": f"{email}", "callback_data": "null"}],
                    [{"text": "تسجيل الدخول 🔘", "callback_data": "home"}],
                ],
            )
        else:
            ctx.answer("لم تقم بإنشاء حساب 🙄")
        return True

    elif data == "log":
        ensure_dict(ctx.info, cid)["stop"] = "!"
        ctx.save_info()
        keyboard = keys("", ctx.key)
        bot("editmessagetext", {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": "الرجاء إدخال كلمة المرور 🔑\n\n🎛 لنتأكد من أنك صاحب الحساب ☎️",
            "reply_markup": keyboard,
        })
        return True

    elif list_get(ex, 0) == "ok" and stop is not None:
        co = list_get(ex, 1, "") + list_get(ex, 2, "")
        if list_get(ex, 1) == "-----":
            co = ""
        keyboard = keys(co, ctx.key)
        bot("editmessagetext", {
            "message_id": message_id,
            "chat_id": chat_id,
            "text": "الرجاء إدخال كلمة المرور 🔑\n\n🎛 لنتأكد من أنك صاحب الحساب ☎️ ",
            "reply_markup": keyboard,
        })
        return True

    elif data and re.search(r"(del)#(\d+)", data) and stop is not None:
        res = re.search(r"(del)#(\d+)", data)
        result = res.group(2)[:-1] if res else ""
        keyboard = keys(result, ctx.key)
        bot("editmessagetext", {
            "message_id": message_id,
            "chat_id": chat_id,
            "text": "الرجاء إدخال كلمة المرور 🔑\n\n🎛 لنتأكد من أنك صاحب الحساب ☎️",
            "reply_markup": keyboard,
        })
        return True

    elif data and re.search(r"(true)#(\d+)", data) and stop is not None:
        m = re.search(r"(true)#(\d+)", data)
        if m and str(m.group(2)) == str(get_nested(ctx.check, cid, "pass")):
            ctx.edit("جار التحقق ...")
            ctx.edit(
                "تم التحقق بنجاح ✔",
                [[{"text": "⁞ متابعة الدخول ✅", "callback_data": "home"}]],
            )
            ensure_dict(ctx.info, cid).pop("stop", None)
            ctx.save_info()
        else:
            ctx.answer("خطأ يرجى المحاولة مجددا ☹")
        return True

    elif data == "infouse":
        ctx.edit(
            "\n- مرحباً عزيزي.\n\n"
            "- اولاً: هذا البوت مخصص لعمل ارقام وهمية لجميع مواقع التواصل الإجتماعي.\n"
            "- ثانياً: هذا البوت لايتحمل مسؤولية الارقام في حالة أنها انسرقت او انحظرت , بمعنى: البوت غير مسؤول عن الرقم بعد شرائه.\n"
            "- يرجى عدم استعمال الارقام في أشياء قد تغضب الله عزوجل او تنحرف عن المسار الاسلامي كالإختراقات والإبتزازات والمعاكسات وغيرها.\n\n"
            "- تعليمات بسيطة حول البوت:\n\n"
            "- اولاً: البوت يقوم بشراء الأرقام تلقائياً من موردين بالجملة, ثم يقوم بتجزئتها وبيعها لعملائنا الأكارم, لذلك ياعزيزي نحن لا نستطيع فحص جميع الارقام في حالة كانت مستخدمة او جديدة, ببساطه, يمكنك إلغاء الارقام المستخدمة من قبل وشراء الارقام الجديده فقط.\n"
            "- ثانياً: قد لاتصل الأكواد الى بعض الأرقام, لذلك ياعزيزي يمكنك دائماً إستخدام واتساب أعمال تم نشره في قناتنا على التيليجرام, [إضغط هنا](https://t.me/SIM5SC/12).\n\n"
            "- ثالثاً: يوجد نظام تصنيف في حالة كنت تبحث عن أرقام مميزة, تبحث عن رقم مختار, تلعب بالارقام (شراء,الغاء,شراء,إلغاء..الخ), سوف يتم خصم رصيد حسابك كاملاً تلقائياً.\n\n"
            "- تعليمات بسيطة ومبدأيه:\n\n"
            "- عند شراء رقم, قم بفحصه أولاً, ماإذا كان الرقم جديداً أو لا.\n"
            "- لفحص الرقم, أضغط على زر (رؤية الرقم في واتساب) بعد شراء الرقم, سيقوم بتوجيهك الى الواتساب, في حالة قال لك ( الرقم ليس في واتساب ) هذا يعني ان الرقم جديد, ولم يستخدم في واتساب من قبل.\n"
            "- اما في الحالات الأخرى فهذا يعني أن الرقم مستخدم في واتساب ولا نتحمل مسؤولية تفعيله في اي حال من الاحوال.\n\n"
            "- أما بالنسبة لوصول الكود, بعض الارقام لايصل لها الكود احياناً, لذلك عليك اولاَ استخدام نسخه واتساب اعمال خاصه بطلب الأكواد ام نشرها بالفعل على قناتنا [إضغط هنا لتحميلها](https://t.me/SIM5SC/12).\n"
            "- في حالة انه لم يصل الكود في هذه النسخه, قم بعمل ارسال رسالة مجدداً في الواتساب وانتظر نصف دقيقة واضغط تحديث, في حالة انه لم يصل بعد, قم بإلغائه وشرا رقم آخر.\n\n"
            "- للإستفسار تواصل معنا: [@dsjnk1001]\n",
            [
                [{"text": "رجوع ⏪", "callback_data": "login_pannel"}],
                [{"text": "❗️تواصل مع الإدارة 🎬", "callback_data": "help"}],
            ],
        )
        return True

    elif data == "settings":
        ctx.edit(
            "¦ - 🏆 الاعددادات الخاصه لبوت  بوت بيرمو\n"
            "¦ - 🪗يرجئ التحكم في الازرار بالاسفل .\n",
            [
                [{"text": "¦ - تغيير كلمه السر ??.", "callback_data": "chang"}],
                [{"text": "¦ - معلومات حسابي 🗞.", "callback_data": "inf"}],
                [{"text": "¦ - مسح سجل الارقام 🗑.", "callback_data": "del_num"}],
                [{"text": "¦ - حذف حسابي ❎.", "callback_data": "delete_account"}],
                [{"text": "¦ - سجل حسابك الشخصي♻️.", "callback_data": "my_chart"}],
                [{"text": "¦ - تسجيل الخروج ❌.", "callback_data": "login_pannel"}],
                [{"text": "رجوع ⏪", "callback_data": "home"}],
            ],
        )
        return True

    elif data == "inf":
        mail = get_nested(ctx.check, cid, "mail", default="")
        passwd = get_nested(ctx.check, cid, "pass", default="")
        pts = get_nested(ctx.info, "members", mail, "point", default="")
        ctx.edit(
            f"👨‍✈️ ⁞\xa0 اهلا بك:\n"
            f" [{fname}](tg://user?id={chat_id})\xa0 🤍🌺\n\n"
            f"🧩 ⁞\xa0 ايدي حسابك: {ctx.user_id} 🆔\n"
            f"🏛️ ⁞\xa0 رصيدك: ₽ {pts} 💰\n"
            f"☎️ ⁞ الإيميل : {mail}\n"
            f"🔑 ⁞ كلمة المرور : {passwd}",
            hom,
        )
        return True

    elif data == "chang":
        ctx.edit("ارسل كلمة المرور الجديدة 🗝", hom)
        ensure_dict(ctx.info, cid)["mode"] = "chang"
        ctx.save_info()
        return True

    elif text and re.search(r"\d+", text) and mode == "chang":
        ctx.send("تم تغيير كلمة المرور بنجاح ✅", backk)
        ensure_dict(ctx.check, cid)["pass"] = text
        ctx.save_check()
        ensure_dict(ctx.info, cid).pop("mode", None)
        ctx.save_info()
        return True

    elif data == "del_num":
        ctx.edit(
            "هل أنت متأكد من أنك تريد الحذف سيتم حذف سجل كل الأرقام الذي قمت بشرائها 🙄",
            [
                [
                    {"text": "نعم 😎", "callback_data": "yesIneed"},
                    {"text": "إلغاء ⛔", "callback_data": "settings"},
                ]
            ],
        )
        return True

    elif data == "yesInedd":
        ctx.edit("تم حذف الحساب ✅", backk)
        return True

    elif data == "delete_account":
        ctx.edit(
            "سيتم حذف حسابك من البوت 🙄 هل تود المتابعة",
            [
                [
                    {"text": "نعم ??", "callback_data": "yes"},
                    {"text": "إلغاء ⛔", "callback_data": "settings"},
                ]
            ],
        )
        return True

    elif data == "yes":
        ctx.edit("تم حذف الحساب بنجاح ✔", backk)
        ensure_dict(ctx.check, cid).pop("mail", None)
        ensure_dict(ctx.check, cid).pop("pass", None)
        ctx.save_check()
        return True

    elif data == "my_chart":
        ctx.edit("إليك سجل حسابك الشخصي 👇👇", backk)
        chart_path = f"data/{cid}.json"
        try:
            with open(chart_path, "rb") as f:
                bot("senddocument", {"chat_id": chat_id}, files={"document": f})
        except FileNotFoundError:
            pass
        return True

    elif data == "collect":
        mail = get_nested(ctx.check, cid, "mail", default="")
        link = f"https://t.me/{ctx.bot_username}?start=" + jello_append(encrypt(mail), "en")
        invit = get_nested(ctx.refral, mail, "invit", default="")
        ctx.edit(
            f"☑️ اهلا بك عزيزي 🖤☺️\n\n"
            f"📬 الميزة هذي تقدم لك كسب رصيد مجانا وذلك عبر رابط إحالتك الذي ستقوم بنشرة عند أصدقائك وعندما يقوم أحد أصدقائك ب التسجيل في البوت عبر رابط إحالتك سيكون من ضمن فريقك في البوت وستحصل على {ctx.set_coin_url} روبل 💸\n\n"
            f"💠 رابط إحالتك: \n{link}\n"
            f"🫂 عدد أعضاء فريقك: {invit}",
            [[{"text": "▼ القائمة الرئيسيه 🏡 ▲", "callback_data": "home"}]],
        )
        return True

    elif list_get(tex, 0) == "/start":
        link = decrypt(jello_append(list_get(tex, 1, ""), "de"))
        art = get_nested(ctx.check, link, "idd", default="")
        ctx.send(f"{art} elias")
        my_mail = get_nested(ctx.check, cid, "mail")
        if get_nested(ctx.refral, cid, "ref") is None and link != get_nested(ctx.check, my_mail, "idd"):
            ref_d = ensure_dict(ctx.refral, link)
            ref_d["invit"] = int(ref_d.get("invit") or 0) + 1
            ensure_dict(ctx.point, "refrals")[cid] = link
            ctx.save_point()
            ctx.save_refral()
            ctx.sendd(
                link,
                f"قام [{chat_id}](tg://user?id={chat_id})  وحصلت على {ctx.set_coin_url} روبل 🎉"
                f" بالدخول إلى فريقك عدد أعضاء فريقك الحالي {ref_d['invit']}",
            )
            ctx.send(
                f"شكرا لإنضمامك إلى البوت الخاص بنا يمكنك إنشاء حساب والتمتع بخدماتنا \n{link} () {art}",
                [[{"text": " 🔘 اضغط هنا للدخول للبوت🏅", "callback_data": "login_pannel"}]],
            )
        return True

    elif data == "search":
        ctx.edit(
            "☑️ للبحث ارسل نداء أو رمز الدوله التي تريد العثور عليها 😉\n\n"
            "🔍 كمثال: نداء اليمن: 967 | نداء روسيا: 7 | نداء كازاخستان: +7 | نداء أمريكا: +1 | نداء كندا: 1000",
            home,
        )
        ensure_dict(ctx.info, cid)["mode"] = "search"
        ctx.save_info()
        return True

    elif list_get(tex, 0) == "نداء" and mode == "search":
        code = list_get(tex, 1, "")
        num_entry = get_nested(ctx.numbers, "num", code)
        if num_entry is not None:
            name = num_entry.get("name", "")
            country = num_entry.get("site-name", "")
            web = num_entry.get("ser", "")
            keyboard_rows = [[
                {"text": "الدولة 🌐", "callback_data": "hello"},
                {"text": "السيرفر 📟", "callback_data": "hmm"},
                {"text": "السعر 💰", "callback_data": "Alwalidee"},
            ]]
            opvalue = ""
            if web == "5sim":
                operators = ctx.info.get("operator", {})
                if isinstance(operators, dict):
                    for pk, op in operators.items():
                        if not isinstance(op, dict):
                            continue
                        opname = op.get("name", "")
                        opvalue = op.get("val", "")
                        prod = safe_get_json(f"https://5sim.net/v1/guest/products/{country}/{opvalue}")
                        pric = get_nested(prod, "whatsapp", "Price")
                        if pric is not None:
                            nesbah = to_float(ctx.info.get("nesbah", 0))
                            price = nesbah / 100.0 * to_float(pric) + to_float(pric)
                            keyboard_rows.append([
                                {"text": f"{name}", "callback_data": "hello"},
                                {"text": f"{opname}", "callback_data": "hmm"},
                                {"text": f"{price} ₽", "callback_data": f"B-N#{code}#whatsapp#{web}#{price}#{opvalue}"},
                            ])
            else:
                chart = safe_get_json(
                    f"http://api.sms-man.com/stubs/handler_api.php?action=getPrices&api_key={API_KEY_SMS_MAN}&country={country}&service=wa"
                )
                cost = to_float(get_nested(chart, country, "cost", default=0))
                nesbah = to_float(ctx.info.get("nesbah", 0))
                price = nesbah / 100.0 * cost + cost
                keyboard_rows.append([
                    {"text": f"{name}", "callback_data": "hello"},
                    {"text": "سيرفر 2⃣", "callback_data": f"B-N#{code}#wa#{web}#{price}"},
                    {"text": f"{price} ₽", "callback_data": f"B-N#{code}#wa#{web}#{price}"},
                ])
            keyboard_rows.append([{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}])
            bot("sendmessage", {
                "chat_id": chat_id,
                "text": f"{country} {opvalue} {web} {name}",
                "message_id": message_id,
                "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
            })
        else:
            ctx.send("لا يتوفر أرقام لهذه الدولة او أنه لم يتم إدراجها من قبل الأدمن 🤷‍♂️", home)
            ensure_dict(ctx.info, cid).pop("mode", None)
            ctx.save_info()
        return True

    elif data == "fav":
        keyboard_rows = [[
            {"text": "الدولة 🌐", "callback_data": "hello"},
            {"text": "السيرفر 📟", "callback_data": "hmm"},
            {"text": "السعر 💰", "callback_data": "Alwalidee"},
        ]]
        name = ""
        fav_nums = ctx.favourite.get("number", {})
        if isinstance(fav_nums, dict):
            for _k, v in fav_nums.items():
                if not isinstance(v, dict):
                    continue
                key_val = v.get("key", "")
                operator = v.get("ope", "")
                app = v.get("app", "")
                num_entry = get_nested(ctx.numbers, "num", key_val, default={})
                name = num_entry.get("name", "")
                country = num_entry.get("site-name", "")
                ser = num_entry.get("ser", "")
                con_key = num_entry.get("con-key", "")
                if ser == "5sim":
                    prod = safe_get_json(f"https://5sim.net/v1/guest/products/{country}/{operator}")
                    price = get_nested(prod, app, "Price", default="")
                    keyboard_rows.append([
                        {"text": f"{name}", "callback_data": "hello"},
                        {"text": f"{operator}", "callback_data": "hmm"},
                        {"text": f"{price} ₽", "callback_data": f"B-N#{con_key}#{app}#{price}#{operator}"},
                    ])
                else:
                    chart = safe_get_json(
                        f"http://api.sms-man.com/stubs/handler_api.php?action=getPrices&api_key={API_KEY_SMS_MAN}&country={country}&service={app}"
                    )
                    cost = to_float(get_nested(chart, country, "cost", default=0))
                    nesbah = to_float(ctx.info.get("nesbah", 0))
                    price = nesbah / 100.0 * cost + cost
                    keyboard_rows.append([
                        {"text": f"{name}", "callback_data": "hello"},
                        {"text": "سيرفر 2", "callback_data": "hmm"},
                        {"text": f"{price} ₽", "callback_data": f"B-N#{con_key}#{app}#{price}"},
                    ])
        keyboard_rows.append([{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}])
        bot("editmessagetext", {
            "chat_id": chat_id,
            "text": (
                f"😁🌸 ⌯ الدولة: {name}\n"
                f"🤧♥️ ⌯ التطبيق : {list_get(ex, 2, '')}. ☑️\n\n"
                f"☑️ ⌯ إختر احد السيرفرات للشراء منه. ☺️🌸\n\n"
                f"🛍️ ⌯ كل سيرفر يقوم بتوفير عدد من الارقام وكل سيرفر له سعر خاص به. 😌🌼"
            ),
            "message_id": message_id,
            "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
        })
        return True

    return False
