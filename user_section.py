# -*- coding: utf-8 -*-
"""
Asees Telegram Bot - user_section.py
تحويل كامل من user-section.php إلى Python 3 دون تغيير المنطق أو النصوص.
"""
import base64
import json
import os
import re

from control import (
    API_KEY_5SIM,
    API_KEY_SMS_MAN,
    API_KEY_SUPER,
    LOG_CHANNEL,
    NNN,
    SUP,
    BotContext,
    bot,
    ensure_dict,
    get_nested,
    is_numeric,
    list_get,
    php_shuffle_substr,
    read_text,
    safe_get,
    safe_get_json,
    to_float,
    to_int,
    write_text,
)


def handle(ctx: BotContext) -> bool:
    if not ctx.update:
        return False

    sharh = (
        f"1- أهلا بك في شرح بوت {ctx.bot_username} ✅\n\n"
        "2- لإستخدام هذا البوت عليك أولاً شحن حسابك بإحدى طرق الدفع المقبولة بالبوت ✅\n\n"
        "3- لشحن حسابك قم بالضغط على زر 💰شحن الرصيد ومن ثم عليك إختيار طريقة دفع متوفرة لديك ومقبولة بالبوت ✅\n\n"
        "4- بعد شحن رصيدك قم بالضغط على زر ☎ شراء رقم من البوت ومن ثم قم بإختيار التطبيق المطلوب ومن ثم الدولة التي تريد رقم لها ✅\n\n"
        "5- في حال عدم وصول الكود يمكنك 🚫 حظر الرقم، لا تقلق لن يتم خصم سعر الرقم من رصيدك إلا بعد وصول الكود ✅\n\n"
        "6- لتحويل رصيد إلى مستخدم آخر قم بالضغط على زر 🔄 تحويل رصيد ثم أرسل أيدي الشخص الذي تريد تحويل الرصيد له ثم أرسل الكمية التي تريد تحويلها، بالتوفيق 🌸✅"
    )

    cid = ctx.chat_id_str
    chat_id = ctx.chat_id
    message_id = ctx.message_id
    message = ctx.message
    text = ctx.text
    data = ctx.data
    fname = ctx.fname
    ex = ctx.ex
    el = ctx.el
    home = [[{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}]]

    # تسجيل العضو في mem/members.txt
    if cid not in ctx.members:
        write_text("mem/members.txt", cid + "\n", append=True)
        ctx.members.append(cid)

    # فحص الحظر
    banned_list = read_text("ban.txt", "").split("\n")
    if cid in banned_list:
        ctx.send("تم تقييدك من استخدام البوت")
        return True

    # وضع الصيانة
    if (text is not None or data is not None) and ctx.stat == "تشغيل":
        ctx.send(
            "البوت تحت الصيانة حاليا , سوف يتم إشعاركم في قناة البوت عند الإكتمال , ونشكر انتظاركم 💙🙂",
            [[{"text": "✥ قناة البوت📢", "url": "t.me/SIM5SC"}]],
        )
        return True

    # فحص الطلب المعلق
    if (data == "home" or text) and get_nested(ctx.info, cid, "checker") == "stop":
        ctx.send("لا يمكنك استخدم البوت نظرا لانه لديك طلب معلق قم بحظر الرقم الذي طلبته او حظره لتتمكن من استخدام البوت")
        return True

    # تهيئة الرصيد الافتراضي
    mail = get_nested(ctx.check, cid, "mail")
    if get_nested(ctx.point, "members", mail, "point") is None:
        ensure_dict(ctx.point, "members", mail)["point"] = 0
        ctx.save_point()

    # التحقق من وجود حساب عند الضغط على القائمة الرئيسية
    if data == "home" and mail is None:
        ctx.answer("لا يمكنك استخدام البوت قم بإنشاء حساب أولا 🛑")
        return True

    mode = get_nested(ctx.info, cid, "mode")

    if text == "/start":
        ensure_dict(ctx.info, "members", cid)["mode"] = None
        ctx.save_info()
        ctx.send(
            "\n🙋‍♂️ • أهلاً بكم في بوت تانجرو الاول والأقوائ علئ التليجرام. \n\n"
            "🤚 • اضغط هنا للإنضمام الئ  [قناة البوت](https://t.me/W_78_22)\n\n"
            "🙅🏼 • ادارة البوت:  [عبودي الشرعبي](https://t.me/dsjnk1001)\n\n"
            "☑️  •  اضغط على زر لبدء الإستخدام. ⏬\n",
            [
                [{"text": "☑️ • بدء الإستخدام .", "callback_data": "login_pannel"}],
                [{"text": "↗️ • قناة البوت الرسمية .", "url": "t.me/SIM5SC"}],
            ],
        )
        return True

    elif data == "home":
        ensure_dict(ctx.info, "members", cid)["mode"] = None
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        pts = get_nested(ctx.point, "members", mail, "point", default=0)
        ctx.edit(
            f"👨‍✈️ ⁞\xa0 اهلا بك:[{fname}](tg://user?id={chat_id})\xa0 🤍🌺\n"
            f"👨🏻‍✈️ ⌯ إليك تفاصيل حسابك 📋👇\n"
            f"🏦 ⌯ حسابك: {mail}\n"
            f"🗃 ⌯ ايدي حسابك: {ctx.user_id} 🆔\n"
            f"💸 ⌯ رصيدك: ₽ {pts} 💰\n"
            f"☑ ⌯\xa0 قناة البوت : @W_78_22\n\n"
            f"♻️ ⌯\xa0 تحكم الان عبر الأزرار بالأسفل. 🤗🌸",
            [
                [{"text": "⌯\xa0 شراء أرقام ☎️.", "callback_data": "numbers"}],
                [
                    {"text": "⌯ الأرقام الجاهزة🎗.", "callback_data": "readynumbers"},
                    {"text": "⌯ شحن رصيدك 💰.", "callback_data": "shahn"},
                ],
                [{"text": "🎉 دعوة الأصدقاء", "callback_data": "collect"}],
                [
                    {"text": "⌯ عروض البوت 💫.", "callback_data": "offers"},
                    {"text": "⌯ البحث السريع🔍.", "callback_data": "search"},
                ],
                [{"text": "⌯ قسم الـرشـق 👤.", "callback_data": "rash"}],
                [
                    {"text": "⌯ سجل حسابك 🗄.", "callback_data": "info"},
                    {"text": "⌯ تحويل روبل 🔄.", "callback_data": "transfer"},
                ],
                [{"text": "⁞ المفضلة 🌟", "callback_data": "fav"}],
                [
                    {"text": "⌯ قسم الإعدادات ⚙.", "callback_data": "settings"},
                    {"text": "⌯ قسم الوكلاء 🧑🏼‍💻.", "callback_data": "wak"},
                ],
                [{"text": "⌯ تواصل مع الادارة 📮.", "callback_data": "help"}],
            ],
        )
        return True

    elif list_get(el, 0) == "/start" and len(el) > 1 and not re.search(r"\d+", el[1]):
        try:
            padded = el[1] + "=" * (-len(el[1]) % 4)
            link = base64.b64decode(padded).decode("utf-8", errors="ignore")
        except Exception:
            link = ""
        idd = get_nested(ctx.check, link, "idd")
        if get_nested(ctx.refral, cid, "ref") is None and str(idd) != cid:
            ref_d = ensure_dict(ctx.refral, str(idd))
            ref_d["invit"] = to_int(ref_d.get("invit", 0)) + 1
            ensure_dict(ctx.refral, cid)["ref"] = link
            ctx.save_refral()
            ctx.sendd(
                idd,
                f"قام [{chat_id}](tg://user?id={chat_id})  بالدخول إلى فريقك عدد أعضاء فريقك الحالي {ref_d['invit']}",
            )
            ctx.send(
                "شكرا لإنضمامك إلى البوت الخاص بنا يمكنك إنشاء حساب والتمتع بخدماتنا ",
                [[{"text": " 🔘 اضغط هنا للدخول للبوت🏅", "callback_data": "login_pannel"}]],
            )
        return True

    elif list_get(ex, 0) == "numbers":
        ctx.edit(
            "\n✅ - يرجى إختيار البرنامج الذي تريد تفعيله. ⏬\n\n"
            "☑️ - جميع البرامج تستقبل كود لمرة واحدة فقط.\n",
            [
                [{"text": "-\xa0 واتساب . 🌧", "callback_data": "con#wa#whatsapp"}],
                [
                    {"text": "-\xa0 تيليجرام . ☂", "callback_data": "con#tg#telegram"},
                    {"text": "-\xa0 فيسبوك . 🚀", "callback_data": "con#fb#facebook"},
                ],
                [
                    {"text": "- إيمو . 💥", "callback_data": "con#im#imo"},
                    {"text": "- جوجل .  💫", "callback_data": "con#go#google"},
                ],
                [
                    {"text": "-\xa0 انستقرام . ⛱", "callback_data": "con#ig#instagram"},
                    {"text": "-\xa0 تويتر . 🧳", "callback_data": "con#tw#twitter"},
                ],
                [
                    {"text": "-  يلاشات . ☄", "callback_data": "con#yl#yalla"},
                    {"text": "-  فايبر . 💫", "callback_data": "con#fa#viber"},
                ],
                [{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}],
            ],
        )
        return True

    elif list_get(ex, 0) == "rash":
        ctx.answer("- قسم الرشق مغلق من الادارة موقتاً . 🚫")
        return True

    elif list_get(ex, 0) == "con":
        e1 = list_get(ex, 1, "")
        e2 = list_get(ex, 2, "")
        ctx.edit(
            " •  يرجى اختيار أحد السيرفرات التالية اولاَ⬇️.\n • يوجد اكتر من 180 دولة متوفرة ☑️.",
            [
                [{"text": " ⁞ خدمة البحث السريع 🔎", "callback_data": "searching"}],
                [
                    {"text": "- سيرفر آسيا. ", "callback_data": f"server#Asia#{e1}#{e2}"},
                    {"text": "- سيرفر أفريقيا.", "callback_data": f"server#Africa#{e1}#{e2}"},
                ],
                [
                    {"text": "- سيرفر إمركيا. ", "callback_data": f"server#Amrica#{e1}#{e2}"},
                    {"text": "- سيرفر أوروبا.", "callback_data": f"server#Erub#{e1}#{e2}"},
                ],
                [
                    {"text": "رجوع للخلف 🔙", "callback_data": "numbers"},
                    {"text": "القائمة الرئيسية 🏡", "callback_data": "home"},
                ],
            ],
        )
        return True

    elif data == "searching":
        ctx.send("ارسل النداء")
        ensure_dict(ctx.info, cid)["mode"] = "search"
        ctx.save_info()
        return True

    elif text and re.search(r"[0-9]+", text) and mode == "search":
        num_entry = get_nested(ctx.numbers, "num", text)
        if num_entry is not None:
            ser = num_entry.get("ser", [])
            cont = num_entry.get("name", "")
            s_list = "".join(f"{k}-" for k in ser) if isinstance(ser, list) else f"{ser}-"
            ctx.send(
                f"\n¦ يرجئ اختيار التطبيق التي تريد تفعيل الرقم عليه لدولة {cont}✅\n"
                f"¦ يوجد تطبيقات متنوعه للتفعيل ♻️☺️🍁\n",
                [
                    [{"text": "¦ واتساب 🪗", "callback_data": f"Buy#{text}#{s_list}#wa#whatsapp"}],
                    [
                        {"text": "¦ تليجرام  🎬", "callback_data": f"Buy#{text}#{s_list}#tg#telegram"},
                        {"text": "¦ فيس بوك  🎲", "callback_data": f"Buy#{text}#{s_list}#fb#facebook"},
                    ],
                    [
                        {"text": "¦ ايمو  🎼", "callback_data": f"Buy#{text}#{s_list}#im#imo"},
                        {"text": "¦ جوجل 🎯", "callback_data": f"con2#{text}#go#google"},
                    ],
                    [
                        {"text": "¦ انستجرام ⛱", "callback_data": f"Buy#{text}#{s_list}#ig#instagram"},
                        {"text": "¦ تويتر 📲", "callback_data": f"Buy#{text}#{s_list}#tw#twitter"},
                    ],
                    [
                        {"text": "¦ يلا شات 🔋", "callback_data": f"Buy#{text}#{s_list}#yl#yalla"},
                        {"text": "¦ فايبر 💡", "callback_data": f"Buy#{text}#{s_list}#fa#viber"},
                    ],
                    [{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}],
                ],
            )
        else:
            ctx.send("لم يتم اضافه")
        return True

    elif data == "wak":
        keyboard_rows = [[
            {"text": "👨‍✈️ الوكيل.", "callback_data": "."},
            {"text": "🛒 الرابط. ", "callback_data": "."},
        ]]
        wak_map = ctx.numbers.get("wak", {})
        if isinstance(wak_map, dict):
            for k, val in wak_map.items():
                if not isinstance(val, dict):
                    continue
                name = val.get("name")
                usr = val.get("user", "")
                if name is not None:
                    keyboard_rows.append([
                        {"text": f"{name}", "callback_data": f"wakel#{k}"},
                        {"text": "اضغط", "url": f"t.me/{usr}"},
                    ])
        keyboard_rows.append([{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}])
        bot("editmessagetext", {
            "chat_id": chat_id,
            "text": "🔰 - مرحباً بك عزيزي العميل في قسم وكلاء البوت الرسميين لـ بوت ⌯ تانجرو ✅.",
            "message_id": message_id,
            "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
        })
        return True

    elif list_get(ex, 0) == "wakel":
        wkey = list_get(ex, 1, "")
        nam = get_nested(ctx.numbers, "wak", wkey, "name", default="")
        usr = get_nested(ctx.numbers, "wak", wkey, "user", default="")
        keyboard_rows = [
            [{"text": "🛑 -  الابلاغ !", "url": "t.me/EFZFF"}],
            [{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}],
        ]
        bot("editmessagetext", {
            "chat_id": chat_id,
            "text": (
                f"\n🧑‍✈️ - الوكيل:- {nam}\n"
                f"🛒 - يوزر الوكيل:- @{usr}\n\n"
                f"🎁 - وكيل معتمد من إدارة البوت✅.\n\n"
            ),
            "message_id": message_id,
            "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
        })
        return True

    elif list_get(ex, 0) == "server":
        target_con = list_get(ex, 1, "")
        e2 = list_get(ex, 2, "")
        e3 = list_get(ex, 3, "")
        rows_dict = {}
        i = 0
        e = 0
        num_map = ctx.numbers.get("num", {})
        if isinstance(num_map, dict):
            for k, val in num_map.items():
                if not isinstance(val, dict):
                    continue
                ser = val.get("ser", [])
                s_list = "".join(f"{x}-" for x in ser) if isinstance(ser, list) else f"{ser}-"
                if val.get("con") == target_con:
                    i += 1
                    if i % 3 == 0:
                        e += 1
                    name = val.get("name", "")
                    rows_dict.setdefault(e, []).append({
                        "text": str(name),
                        "callback_data": f"Buy#{k}#{s_list}#{e2}#{e3}",
                    })
        keyboard_rows = [rows_dict[k] for k in sorted(rows_dict.keys())]
        keyboard_rows.append([
            {"text": "للخلف ⏯", "callback_data": f"con#{e2}#{e3}"},
            {"text": "القائمة الرئيسية 🏡", "callback_data": "home"},
        ])
        bot("editmessagetext", {
            "chat_id": chat_id,
            "text": "أختر الدولة الذي تريد شراء رقم لها يوجد أكثر من 100 دولة وبسيرفرات مختلفة اختر ما يناسبك",
            "message_id": message_id,
            "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
        })
        return True

    elif data == "offers":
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
                ser = val.get("ser", [])
                con = str(val.get("con", ""))
                s_list = "".join(f"{x}-" for x in ser) if isinstance(ser, list) else f"{ser}-"
                name = val.get("name", "")
                price = val.get("price", "")
                app_label = list_get(con.split("#"), 1, "")
                keyboard_rows.append([
                    {"text": str(name), "callback_data": f"B-N#{k}#{s_list}#{price}"},
                    {"text": app_label, "callback_data": f"Buy2#{k}#{s_list}#{con}"},
                    {"text": str(price), "callback_data": f"Buy2#{k}#{s_list}#{con}"},
                ])
        keyboard_rows.append([{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}])
        bot("editmessagetext", {
            "chat_id": chat_id,
            "text": "⏬ - قائمة العروض المتوفرة بالبوت. ☑️",
            "message_id": message_id,
            "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
        })
        return True

    elif list_get(ex, 0) == "Buy":
        num_key = list_get(ex, 1, "")
        e2 = list_get(ex, 2, "")
        app1 = list_get(ex, 3, "")
        app2 = list_get(ex, 4, "")
        num_entry = get_nested(ctx.numbers, "num", num_key, default={})
        ser = num_entry.get("ser", [])
        if not isinstance(ser, list):
            ser = [ser] if ser else []
        con = num_entry.get("con", "")
        name = num_entry.get("name", "")
        keyboard_rows = [[
            {"text": "السيرفر⏬", "callback_data": "hello"},
            {"text": "الكمية🔺.", "callback_data": "hmm"},
            {"text": "السعر 💰", "callback_data": "Alwalidee"},
        ]]
        if "5sim" in ser:
            price = num_entry.get("price")
            if price is not None:
                keyboard_rows.append([
                    {"text": " سيرفر1⚡️.", "callback_data": "nothings"},
                    {"text": "", "callback_data": f"add#{num_key}#{e2}#"},
                    {"text": f"{price} ₽", "callback_data": f"B-N#{num_key}#5sim#{price}#{app2}"},
                ])
        if "man" in ser:
            price = num_entry.get("price", "")
            keyboard_rows.append([
                {"text": "سيرفر2⚡️.", "callback_data": "nothings"},
                {"text": "", "callback_data": f"add#{num_key}#{e2}"},
                {"text": f"{price} ₽", "callback_data": f"B-N#{num_key}#man#{price}#{app1}"},
            ])
        if "super" in ser and app2 in ("whatsapp", "telegram"):
            ap = 2 if app2 == "whatsapp" else 5
            cost = 16 if app2 == "whatsapp" else 14
            nesbah = to_float(ctx.info.get("nesbah", 0))
            price = nesbah + cost
            keyboard_rows.append([
                {"text": "سيرفر3⚡️.", "callback_data": "nothings"},
                {"text": f"{price} ₽", "callback_data": f"B-N#{num_key}#super#{price}#{ap}"},
            ])
        keyboard_rows.append([{"text": "تحديث الصفحة 🔁", "callback_data": f"Buy#{num_key}#{e2}#{app1}#{app2}"}])
        keyboard_rows.append([
            {"text": "للخلف ⏯", "callback_data": f"server#{con}#{app1}#{app2}"},
            {"text": "القائمة الرئيسية 🏡", "callback_data": "home"},
        ])
        bot("editmessagetext", {
            "chat_id": chat_id,
            "text": (
                f"😁🌸 ⌯ الدولة: {name}\n"
                f"🤧♥️ ⌯ التطبيق : {app2}. ☑️\n"
                f"☑️ ⌯ إختر احد السيرفرات للشراء منه. ☺️🌸\n\n"
                f"🛍️ ⌯ كل سيرفر يقوم بتوفير عدد من الارقام وكل سيرفر له سعر خاص به. 😌🌼"
            ),
            "message_id": message_id,
            "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
        })
        return True

    elif list_get(ex, 0) == "add":
        num_key = list_get(ex, 1, "")
        web = str(get_nested(ctx.numbers, "num", num_key, "ser", default=""))
        elias = get_nested(ctx.favourite, "number", web, "key")
        if elias is None:
            fav_d = ensure_dict(ctx.favourite, "number", web)
            if web == "5sim":
                fav_d["app"] = list_get(ex, 2, "")
                fav_d["ok"] = "🌟"
                fav_d["ope"] = list_get(ex, 3, "")
                fav_d["key"] = num_key
            else:
                fav_d["ok"] = "🌟"
                fav_d["key"] = num_key
            ctx.save_favourite()
            ctx.answer("تم إضافة الرقم الى قسم الأرقام المفضلة 🌟 \n اعمل تحديث للصفحة 🔃")
        else:
            ctx.answer("تم حذف الرقم من الأرقام المفضلة 🗑")
            ensure_dict(ctx.favourite, "number").pop(web, None)
            ctx.save_favourite()
        return True

    elif data == "shahn":
        ctx.edit(
            "\n☑️  • قسم شحن رصيد الروبل الخاص بك:\n\n"
            "🌀 • يمكنك شحن رصيدك من الإدارة مباشرة او عبر التواصل مع الوكلاء.\n"
            "🪗 • نقبل جميع طرق الدفع المذكورة بالأسفل: ⬇️\n\n"
            "🙅🏼 • إذا كنت لا تملك طريقة دفع من الأسفل، تواصل مع الإدارة الخاصة بالبوت: @dsjnk1001\n",
            [
                [{"text": "💲 • إيداع كريمي {شمال - جنوب}.", "url": "https://t.me/dsjnk1001"}],
                [{"text": "💲 • تحويل صرافات { شمال - جنوب}. ", "url": "https://t.me/dsjnk1001"}],
                [{"text": "💲 • كروت شحن { سوا - مبايلي }.", "url": "https://t.me/dsjnk1001"}],
                [{"text": "💲 • العملات رقمية {جميعها مقبولة}.", "url": "https://t.me/dsjnk1001"}],
                [{"text": "💲 • البنوك الإكترونية {بايير - بايبال}.", "url": "https://t.me/dsjnk1001"}],
                [{"text": "👨🏻‍💻 • ادارة البوت{ لشحن حسابك}.", "url": "https://t.me/dsjnk1001"}],
                [{"text": "🔙 الرجوع إلى الصفحة الرئيسية", "callback_data": "home"}],
            ],
        )
        return True

    elif data and re.search(r"buycard#([0-9]+)#([0-9]+)#([A-Za-z0-9]+)", data):
        m = re.search(r"buycard#([0-9]+)#([0-9]+)#([A-Za-z0-9]+)", data)
        pts = get_nested(ctx.point, "members", mail, "point", default=0)
        ctx.edit(
            f"⛔️ سيتم خصم ₽ {list_get(ex, 1, '')} من رصيد حسابك ✅🔄 مقابل شراء كرت شحن ₽ {list_get(ex, 1, '')} روبل ♈️\n"
            f"💳 رصيدك الان هو:{pts}💰\n\n"
            f"☑️ هل أنت موافق على ذالك أم لا!! ⬇️\n",
            [[
                {"text": "موافق | ✅", "callback_data": f"okk#{m.group(1)}#{m.group(2)}#{m.group(3)}"},
                {"text": "الإلغاء والرجوع | ⛔", "callback_data": "home"},
            ]],
        )
        return True

    elif data and re.search(r"okk#([0-9]+)#([0-9]+)#([A-Za-z0-9]+)", data):
        m = re.search(r"okk#([0-9]+)#([0-9]+)#([A-Za-z0-9]+)", data)
        res_price = to_float(m.group(1))
        res_amount = to_int(m.group(2))
        if res_amount > 0:
            cur_pts = to_float(get_nested(ctx.point, "members", mail, "point", default=0))
            if res_price <= cur_pts:
                ctx.numbers["baageel"] = to_int(ctx.numbers.get("baageel", 0)) + 1
                ctx.save_numbers()
                acode = php_shuffle_substr("abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMNOBQRSTUVWXYZ", 1, 10)
                code = f"{ctx.numbers['baageel']}{acode}"
                balance = cur_pts - res_price
                ctx.edit(
                    f"✳️ ⁞ تم شراء الكرت بنجاح!\n\n"
                    f"☎️ ⁞ الكود: {code}\n"
                    f"💬 ⁞ السعر: {m.group(1)}\n"
                    f"🌀 ⁞ رصيدك الحالي:  {balance}\n\n"
                    f"💰 ⁞ رصيدك السابق: ₽ {cur_pts}\n\n"
                    f"✅ تمت العملية  بنجاح. 😉♥️",
                    home,
                )
                ensure_dict(ctx.point, "members", mail)["point"] = balance
                ctx.save_point()
                ensure_dict(ctx.numbers, code)["price"] = m.group(1)
                ctx.save_numbers()
                ctx.static["cards"] = to_int(ctx.static.get("cards", 0)) + 1
                ensure_dict(ctx.static, cid)["cards"] = to_int(get_nested(ctx.static, cid, "cards", default=0)) + 1
                ctx.save_static()
                ch_d = ensure_dict(ctx.chart, cid)
                bc = ch_d.get("buycards")
                if not isinstance(bc, list):
                    bc = []
                bc.append(code)
                ch_d["buycards"] = bc
                ctx.save_chart()
            else:
                ctx.answer("رصيدك غير كافي لإتمام العملية")
        else:
            ctx.answer("لقد انتهت الكروت لهذه الفئه انتظر حتى يتم توفيرها")
        return True

    elif data == "help":
        ctx.edit(
            "👨‍✈|أهلاً صديقي.\n\n"
            "📍|أنت الأن في التواصل مع الدعم، أي رسالة ارسلها سيتم إيصالها الئ الأدارة فوراً.\n"
            "📊|أي مشكلة واجهتك في البوت فقط قم بإرسالها هنا الان،ولااتنسئ إرفاقها مع الأيدي الخاص بك بالبوت.\n"
            "🕐|متواجدون علئ مدار الساعة.\n\n"
            "❎|تجنب إرسال الاساءات إن أمكن.",
            [[{"text": "الغاء التواصل ⛔", "callback_data": "login_pannel"}]],
        )
        ensure_dict(ctx.info, cid)["mode"] = "help"
        ctx.save_info()
        return True

    elif data and re.search(r"send#([0-9]+)#([0-9]+)", data):
        s = re.search(r"send#([0-9]+)#([0-9]+)", data)
        ctx.send("ارسل رسالتك الآن")
        ensure_dict(ctx.info, cid)["mode"] = "id"
        ensure_dict(ctx.info, cid)["mid"] = s.group(2)
        ensure_dict(ctx.info, cid)["idmem"] = s.group(1)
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
        })
        return True

    elif message and mode == "help":
        msg_type = "نص" if text is not None else "ميديا"
        bot("copymessage", {
            "chat_id": ctx.admin,
            "message_id": message_id,
            "from_chat_id": chat_id,
        })
        ctx.sendd(
            ctx.admin,
            f"📨 | رسالة جديدة \n"
            f"-----------------------------\n"
            f"🧑‍✈️ | المرسل :- {fname}\n"
            f"🆔 | ايدي المرسل :- {chat_id}\n"
            f"🗒 | نوع الرسالة :- {msg_type}\n"
            f"-----------------------------\n"
            f"هل تريد الرد على الرسالة 🙄🙄",
            [[{"text": "الرد على الرسالة ✅", "callback_data": f"send#{chat_id}#{message_id}"}]],
        )
        ensure_dict(ctx.info, cid).pop("idmem", None)
        ensure_dict(ctx.info, cid).pop("mid", None)
        ctx.save_info()
        ctx.send("تم وصول رسالتك الى الإدارة انتظر حتى يتم الرد عليك")
        return True

    elif data == "card":
        ctx.edit("قم باسال الكرت", home)
        ensure_dict(ctx.info, cid)["mode"] = "card"
        ctx.save_info()
        return True

    elif text and re.search(r"([A-Za-z0-9])+", text) and mode == "card":
        price_val = get_nested(ctx.numbers, text, "price")
        if price_val is None:
            ctx.send("الكرت هذا غير موجود أو تم استخدامه", home)
        else:
            price_f = to_float(price_val)
            cur = to_float(get_nested(ctx.point, "members", mail, "point", default=0))
            last = cur - price_f
            new_pts = cur + price_f
            ensure_dict(ctx.point, "members", mail)["point"] = new_pts
            ctx.save_point()
            ctx.send(
                f"تم شحن حسابك ب {price_val}\n"
                f"--------------------------\n"
                f"💰 ⁞ رصيدك السابق :-  {last}\n"
                f"💵 ⁞ رصيدك الحالي :- {new_pts}\n"
                f"-------------------------\n"
                f"شكرا لاستخدامك البوت🌟",
                home,
            )
            ensure_dict(ctx.info, cid)["mode"] = None
            ctx.save_info()
            ctx.sendd(
                ctx.admin,
                f"⚜ New Card has discharge  :\n\n📝 Code: {text}\n🧭 ID: {chat_id}\n"
                f"🎫 Name:\n[{fname}](tg://user?id={chat_id})\n💰 Price: ₽ 5",
            )
            st_u = ensure_dict(ctx.static, cid)
            st_u["cards"] = to_int(st_u.get("cards", 0)) + 1
            st_u["cardcount"] = to_int(st_u.get("cardcount", 0)) + 1
            st_u["shahn"] = to_int(st_u.get("shahn", 0)) + 1
            ctx.save_static()
            ensure_dict(ctx.numbers, text).pop("price", None)
            ctx.save_numbers()
            ch_d = ensure_dict(ctx.chart, cid)
            cards_list = ch_d.get("cards")
            if not isinstance(cards_list, list):
                cards_list = []
            cards_list.append(text)
            ch_d["cards"] = cards_list
            ctx.save_chart()
        return True

    elif data == "How":
        ctx.edit(sharh, home)
        return True

    elif data == "transfer":
        ctx.edit(
            "\n✅ | يمكنك الأن شحن حسابك العميل خصمها من حسابك!. \n"
            "⚠️ | أقل مبلغ للشحن:\xa0 20.00روبل✅.\n\n"
            "✳️ | هل تريد شحن رصيد الئ حساب أخر؟.\n",
            [[
                {"text": "تأكيد ✅", "callback_data": "continue"},
                {"text": "الإلغاء والرجوع ⛔", "callback_data": "home"},
            ]],
        )
        return True

    elif data == "info":
        complete = ctx.static.get("conum") or 0
        cardnum = ctx.static.get("cards") or 0
        ready = ctx.static.get("ready") or 0
        usco = get_nested(ctx.static, cid, "conum") or 0
        usready = get_nested(ctx.static, cid, "ready") or 0
        uscards = get_nested(ctx.static, cid, "cards") or 0
        usrobel = get_nested(ctx.point, "members", mail, "point") or 0
        member = len(ctx.members)
        ctx.edit(
            f"☑️ ⁞ إحصائيات استخدام بوت : 🌻🌞\n\n"
            f"👬 ⁞ عدد المستخدمين النشطين: {{ {member} }} \n"
            f"✅ ⁞ عدد الأرقام المكتملة: {{ {complete} }} \n"
            f"🏷 ⁞ عدد الكروت التي تم شراوها: {{ {cardnum} }} \n\n"
            f"🌞 ⁞ عدد الأرقام الجاهزة المشتراة: \xa0{ready}  ☑️\n\n"
            f"☑️ ⁞ سجل حسابك الشخصي:\n"
            f"❇️ ⁞ عدد الأرقام الجاهزة التي تم شراؤها: {{ {usready} }} \n"
            f"✅ ⁞ إحصائيات أرقامك المكتملة: {{ {usco} }} \n"
            f"🏦 ⁞ إحصائيات كروتك المشترى: {{ {uscards} }} \n"
            f"💰 ⁞ إحصائيات الروبل المتبقي: {{ {usrobel} ₽ }} \n\n"
            f"💹 ⁞ تم بدء نظام الحوسبة 2022/9/23م ",
            [
                [{"text": "✥ - معلومات حسابي 🗞.", "callback_data": "inf"}],
                [{"text": "✥ - تغيير كلمه السر 🔐.", "callback_data": "chang"}],
                [{"text": "✥القائمه الرئيسية🔷", "callback_data": "home"}],
            ],
        )
        return True

    elif data == "continue":
        pts = to_float(get_nested(ctx.point, "members", mail, "point", default=0))
        if pts > 20:
            ctx.edit("حسنا قم بإرسال ايدي الشخص", home)
            ensure_dict(ctx.info, cid)["mode"] = "send"
            ctx.save_info()
        else:
            bot("answercallbackquery", {
                "callback_query_id": ctx.calid,
                "text": "رصيدك لا يكفي لهذه العملية",
                "show_alert": True,
            })
        return True

    elif is_numeric(text) and mode == "send":
        chartchat = bot("getchat", {"chat_id": text}).get("ok")
        if chartchat:
            ctx.send("حسنا قم بإرسال النقاط الآن")
            ensure_dict(ctx.info, cid)["mode"] = "point"
            ensure_dict(ctx.info, cid)["idm"] = text
            ctx.save_info()
        else:
            ctx.send("هذا المستخدم غير موجود في البوت أو أنه قام بحظره")
        return True

    elif is_numeric(text) and mode == "point":
        amount = to_float(text)
        if amount > 20:
            my_pts = to_float(get_nested(ctx.point, "members", mail, "point", default=0))
            if amount > my_pts:
                return True
            idm = str(get_nested(ctx.info, cid, "idm", default=""))
            target_mail = get_nested(ctx.check, idm, "mail")
            ensure_dict(ctx.point, "members", mail)["point"] = my_pts - amount
            target_pts = to_float(get_nested(ctx.point, "members", target_mail, "point", default=0))
            ensure_dict(ctx.point, "members", target_mail)["point"] = target_pts + amount
            ctx.save_point()
            last = ctx.point["members"][mail]["point"]
            ctx.send(
                f"تم شحن حساب العميل بنجاح ✅.\n"
                f"📟 المرسل : {fname}\n"
                f"🧭 المستلم : [{idm}](tg://user?id={idm})\n"
                f"💵 المبلغ المحول : {text}\n"
                f"💰 الرصيد المتبقي : {last}\n"
                f"==================="
            )
            ctx.sendd(idm, f"💰 ⁞ تم تحويل ₽ {text} إليك!✅ ⁞ من  {fname} ")
            ensure_dict(ctx.info, cid)["idm"] = None
            ensure_dict(ctx.info, cid)["mode"] = None
            ctx.save_info()
        else:
            ctx.send("عذرا لا يمكنك التحويل برصيد اقل من المسموح به")
        return True

    elif list_get(el, 0) == "/start" and len(el) > 1:
        code = el[1].split("#")
        if code[0] == "buy" and len(code) > 1:
            rkey = code[1]
            r_item = get_nested(ctx.readynumber, "ready", rkey, default={})
            number = r_item.get("number")
            price = r_item.get("price", "")
            now = r_item.get("now", "")
            country = r_item.get("country", "")
            if number is not None:
                keyboard_rows = [
                    [
                        {"text": "االحالة ⁉️", "callback_data": "no"},
                        {"text": "السعـــر💲", "callback_data": "no"},
                        {"text": "الدولة 🏴", "callback_data": "no"},
                    ],
                    [
                        {"text": str(now), "callback_data": f"Noyesnum#{rkey}"},
                        {"text": f"{price}.00₽", "callback_data": f"Noyesnum#{rkey}"},
                        {"text": str(country), "callback_data": f"Noyesnum#{rkey}"},
                    ],
                    [{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}],
                ]
                bot("sendmessage", {
                    "chat_id": chat_id,
                    "text": "💯 إليك قائمة الأرقام الجاهزة للواتس اب\n👇 اضغط على احدها للشراء",
                    "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
                })
            else:
                ctx.send("الرقم غير موجود او قد تم شراءه")
        return True

    elif data == "readynumbers":
        ready_map = ctx.readynumber.get("ready")
        if ready_map and isinstance(ready_map, dict):
            keyboard_rows = [[
                {"text": "االحالة ⁉️", "callback_data": "no"},
                {"text": "السعـــر💲", "callback_data": "no"},
                {"text": "الدولة 🏴", "callback_data": "no"},
            ]]
            for zero, val in ready_map.items():
                if not isinstance(val, dict):
                    continue
                keyboard_rows.append([
                    {"text": str(val.get("now", "")), "callback_data": f"Noyesnum#{zero}"},
                    {"text": f"{val.get('price', '')}.00₽", "callback_data": f"Noyesnum#{zero}"},
                    {"text": str(val.get("country", "")), "callback_data": f"Noyesnum#{zero}"},
                ])
            keyboard_rows.append([
                {"text": "تحديث الصفحة 🔂", "callback_data": "readynumbers"},
                {"text": "القائمة الرئيسية 🏡", "callback_data": "home"},
            ])
            bot("EditMessageText", {
                "chat_id": chat_id,
                "message_id": message_id,
                "text": "💯 إليك قائمة الأرقام الجاهزة للواتس اب \n 👇 اضغط على احدها للشراء",
                "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
            })
        else:
            ctx.answer("❌ لا يتوفر أرقام جاهزة حاليا ")
        return True

    elif data and "Noyesnum" in data:
        zero = list_get(ex, 1, "")
        r_item = get_nested(ctx.readynumber, "ready", zero, default={})
        num = str(r_item.get("number", ""))
        price = to_float(r_item.get("price", 0))
        now = r_item.get("now", "")
        country = r_item.get("country", "")
        what = r_item.get("what", "")
        number = (num[:-6] if len(num) > 6 else "") + "••••"
        balance_e = to_float(get_nested(ctx.point, "members", mail, "point", default=0))
        balance = balance_e - price

        if get_nested(ctx.readynumber, cid, "buy") == "stop":
            ctx.answer(" لا يمكنك شراء الرقم الجاهز في نفس وقت شراء رقم آخر قم بإلغاء الرقم السابق ثم حاول مجدداً 🌚")
        elif price > balance_e:
            ctx.send(f"⚠️ ⌯ لايوجد لديك رصيد كافي لشراء هذا الرقم!\n💰 ⌯ رصيدك المتوفر ⪼ ₽{balance_e}")
        elif not zero:
            ctx.send("\n❌ هذا الرقم لم يعد متاحا\n♻ اضغط تحديث الصفحة\n")
        else:
            bot("EditMessageText", {
                "chat_id": chat_id,
                "message_id": message_id,
                "text": (
                    f"\n*☑️ أنت الان تقوم بشراء رقم جاهز من البوت 🌚\n"
                    f"⚠️ معلومات عن الرقم الذي تريد شرائه:\n"
                    f"🏴 الدولة: {country}\n"
                    f"📞 الرقم: {number}\n"
                    f"📲 التطبيق: واتساب - (Whatsapp)\n"
                    f"💰 السعر: {r_item.get('price', '')} ₽\n"
                    f"✨ الحالة: {now} ✅\n"
                    f"⁉️ ملاحظة: {what}\n\n"
                    f"🛃 رصيدك الان هو: ₽ {balance_e} 💰\n"
                    f"🔄 سيكون رصيدك بعد الشراء: ₽ {balance} 🧭\n\n"
                    f"📮 هل أنت موافق على ذالك أو لا!! ⬇️*\n"
                ),
                "parse_mode": "MarkDown",
                "reply_markup": json.dumps({
                    "inline_keyboard": [
                        [
                            {"text": "نعم ✅", "callback_data": f"readdd#{zero}"},
                            {"text": "لا ❌", "callback_data": "readynumbers"},
                        ],
                        [{"text": "القائمة الرئيسية 🏡", "callback_data": "home"}],
                    ]
                }, ensure_ascii=False),
            })
            ensure_dict(ctx.readynumber, cid)["buy"] = "stop"
            ctx.save_ready()
        return True

    elif data and "readdd" in data:
        zero = list_get(ex, 1, "")
        r_item = get_nested(ctx.readynumber, "ready", zero, default={})
        num = r_item.get("number", "")
        code = r_item.get("code", "")
        price = to_float(r_item.get("price", 0))
        country = r_item.get("country", "")
        now = r_item.get("now", "")
        what = r_item.get("what", "")
        idnum = php_shuffle_substr("12345689807", 1, 9)
        cur_pts = to_float(get_nested(ctx.point, "members", mail, "point", default=0))

        if price > cur_pts:
            ctx.answer(f"⚠️ ⌯ لايوجد لديك رصيد كافي لشراء هذا الرقم!\n💰 ⌯ رصيدك المتوفر ⪼ ₽ {cur_pts}")
        elif not zero:
            ctx.answer("\n❌ هذا الرقم لم يعد متاحا\n♻ اضغط تحديث الصفحة\n")
        else:
            ctx.edit(
                f"\n*تم شراء الرقم بنجاح ☑️\n\n"
                f"🔶 الدولة: {country}\n"
                f"📞 الرقم: {num}\n"
                f"♻️ الكود: {code}\n"
                f"💰 السعر: {r_item.get('price', '')} ₽\n"
                f"🆔 ايدي معاملتك: {idnum}\n"
                f"✨ الحالة: {now} ✅\n"
                f"⁉️ ملاحظة: {what}\n\n*\n",
                home,
            )
            ensure_dict(ctx.readynumber, "ready").pop(zero, None)
            ensure_dict(ctx.readynumber, cid).pop("buy", None)
            ctx.save_ready()
            ensure_dict(ctx.point, "members", mail)["point"] = cur_pts - price
            ctx.save_point()
            ctx.static["ready"] = to_int(ctx.static.get("ready", 0)) + 1
            st_u = ensure_dict(ctx.static, cid)
            st_u["ready"] = to_int(st_u.get("ready", 0)) + 1
            st_bot = ensure_dict(ctx.static, "bot")
            st_bot["balance"] = to_float(st_bot.get("balance", 0)) + price
            st_u["minus"] = to_float(st_u.get("minus", 0)) + price
            ctx.save_static()
            ch_d = ensure_dict(ctx.chart, cid)
            nums_list = ch_d.get("numbers")
            if not isinstance(nums_list, list):
                nums_list = []
            nums_list.append(num)
            ch_d["numbers"] = nums_list
            ctx.save_chart()
        return True

    elif list_get(ex, 0) == "B-N":
        price_str = list_get(ex, 3, "0")
        price = to_float(price_str)
        cur_pts = to_float(get_nested(ctx.point, "members", mail, "point", default=0))
        if price <= cur_pts:
            num_key = list_get(ex, 1, "")
            web = list_get(ex, 2, "")
            service = list_get(ex, 4, "")

            if web == "5sim":
                country = get_nested(ctx.numbers, "num", num_key, "site-name", default="")
                sim5 = safe_get(
                    f"https://api1.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}"
                    f"&action=getNumber&service={service}&forward=forward&operator=any&country={country}"
                )
                ex_api = sim5.split(":")
                idnumber = list_get(ex_api, 1, "")
                num_raw = list_get(ex_api, 2, "")
                num = f"+`{num_raw}`" if num_raw else ""

                if sim5 in ("NO_NUMBERS", "BAD_ACTION", "BAD_SERVICE", "ERROR_SQL", "") or not num_raw:
                    ctx.answer("⚠️ ◐ لاتوجد أرقام لهذا السيرفر في الوقت الحالي\n✅ ◐ أعد الضغط علية مجددا او حاول مرة اخرئ.")
                elif sim5 in ("NO_BALANCE", "BAD_KEY"):
                    ctx.answer(f"عذرا عزيزي المشترك لقد انتهى الرصيد في الموقع تخلى بالصبر سيتم اعادة شحن الموقع قريبا 🙃 {service} {country}")
                    ctx.sendd(ctx.admin, "تم إيقاف النقل، إما بسبب تغير api الحساب أو بسبب نقصان الرصيد في الموقع ❌")
                    try:
                        os.unlink("stor/Api.kson")
                    except OSError:
                        pass
                else:
                    ctx.edit(
                        f"\n\n🛍 ¦ تم شراء الرقم بنجاح. ✅\n"
                        f"☎️ ¦ الرقم: {num}\n"
                        f"🎪 ¦ الدولة :{country}\n"
                        f"💭 ¦ الكود:  *Loading*\n"
                        f"🪗 ¦ الحالة: *غير مكتمل ❌*\n"
                        f"💰 ¦ السعر: ₽ : {price_str}\n\n"
                        f"✳️ ¦ تم شراء الرقم بنجاح!\n\n"
                        f"☑️ ¦ إضغط على الرقم لنسخة!\n"
                        f"🧩 ¦ أدخل الرقم في الواتسأب لوصول الكود، ثم أضغط على زر جلب الكود\n",
                        [
                            [{"text": "🪗 ¦ عرض الرقم في واتساب ↖️", "url": f"http://wa.me/{num}"}],
                            [{"text": "💬 ¦ طلب الكود", "callback_data": f"getcode#{num}#{idnumber}#5sim"}],
                            [{"text": "⚠️ ¦ الغاء الرقم", "callback_data": f"bandnumber#{num}#{idnumber}#{price_str}#5sim"}],
                        ],
                    )
                    ctx.sendd(
                        LOG_CHANNEL,
                        f"\n- تم شراء جديد رقم من البوت  ✅.\n"
                        f"☎️ - الرقم: {num}\n"
                        f"🤸‍♂ - التطبيق: {service}\n"
                        f"🎗 - الدوله: {country}\n"
                        f"🆔 - الحساب:  {chat_id}\n"
                        f"🔥 - السعر: {price_str}  ₽\n"
                        f"🎟 - الرصيد المتبقي: {cur_pts - price}\n"
                        f"🏋‍♂ - الايميل : {mail}\n"
                        f"🪗- الموقع: 5sim.net\n",
                    )
                    ensure_dict(ctx.info, cid, web)["check"] = "ban"
                    st_n = ensure_dict(ctx.static, "info", "numbers")
                    st_n["count"] = to_int(st_n.get("count", 0)) + 1
                    st_n["point"] = to_float(st_n.get("point", 0)) + price
                    ctx.save_static()
                    ensure_dict(ctx.point, "members", mail)["point"] = cur_pts - price
                    ctx.save_point()
                    ensure_dict(ctx.info, cid)["checker"] = "stop"
                    ctx.save_info()

            elif web == "man":
                country = NNN.get(num_key, "")
                man = safe_get(
                    f"http://api.sms-man.com/stubs/handler_api.php?action=getNumber"
                    f"&api_key={API_KEY_SMS_MAN}&service={service}&country={country}"
                )
                sms = man.split(":")
                idnumber = list_get(sms, 1, "")
                num_raw = list_get(sms, 2, "")
                num = f"+`{num_raw}`"
                if man == "NO_NUMBERS":
                    ctx.answer("لا يتوفر أرقام حاليا حاول مجددا 😉")
                    return True
                elif man == "NO_BALANCE":
                    ctx.answer("انتهى الرصيد في الموقع انتظر حتى يتم الشحن")
                elif sms[0] == "ACCESS_NUMBER":
                    ctx.edit(
                        f"\n🛍 ¦ تم شراء الرقم بنجاح. ✅\n"
                        f"☎️ ¦ الرقم: {num}\n"
                        f"💭 ¦ الكود:  *Loading*\n"
                        f"🪗 ¦ الحالة: *غير مكتمل ❌*\n"
                        f"💰 ¦ السعر: ₽ : {price_str}\n\n"
                        f"✳️ ¦ تم شراء الرقم بنجاح!\n\n"
                        f"☑️ ¦ إضغط على الرقم لنسخة!\n"
                        f"🧩 ¦ أدخل الرقم في الواتسأب لوصول الكود، ثم أضغط على زر جلب الكود\n",
                        [
                            [{"text": "⚜️ ⌯ عرض رقم في واتساب. ↖️", "url": f"http://wa.me/{num}"}],
                            [{"text": "❇️ ⌯ جلب الكود.", "callback_data": f"getcode#{num}#{idnumber}#man"}],
                            [{"text": "⚠️ ⌯ إلغاء الرقم.", "callback_data": f"bandnumber#{num}#{idnumber}#{price_str}#man"}],
                        ],
                    )
                    ensure_dict(ctx.info, cid, web)["check"] = "ban"
                    st_n = ensure_dict(ctx.static, "info", "numbers")
                    st_n["count"] = to_int(st_n.get("count", 0)) + 1
                    st_n["point"] = to_float(st_n.get("point", 0)) + price
                    ctx.save_static()
                    ensure_dict(ctx.point, "members", mail)["point"] = cur_pts - price
                    ctx.save_point()
                    ensure_dict(ctx.info, cid)["checker"] = "stop"
                    ctx.save_info()
                    ctx.sendd(
                        LOG_CHANNEL,
                        f"\n- تم شراء رقم ✅.\n"
                        f"☎️ - الرقم: {num}\n"
                        f"🚹 - التطبيق: {service}\n"
                        f"🌐 - دولة: {country}\n"
                        f"🆔 - حسابه: [{chat_id}](tg://user?id={chat_id})\n"
                        f"🔥 - السعر: {price_str} ₽\n"
                        f"💴 - الرصيد المتبقي: {cur_pts - price}\n"
                        f"🏋🏽 - الايميل: {mail}\n"
                        f"🎫 - الموقع: sms-activate.ru\n",
                    )
                else:
                    ctx.answer("لا يوجد أرقام حاليا حاول مجددا ( hmm🙂 )")

            elif web == "super":
                country = SUP.get(num_key, "")
                url = f"https://www.supersms.ml/api/getnumber?channel=1&country={country}&pid={service}&secret_key={API_KEY_SUPER}"
                sim5 = safe_get_json(url)
                if not isinstance(sim5, dict):
                    sim5 = {}
                msg = sim5.get("message", "")
                num = str(sim5.get("phone") or "").replace("+", "")
                taskid = sim5.get("taskid", "")
                if msg in (
                    "Phone number not found. Please try again later. (Suggestion: Try another country or another channel)",
                    "8 per 1 minute",
                    "The phone number is not available. Please try again later. (Suggestion: Try another country or another channel)",
                ):
                    ctx.answer("⚠️ ◐ لاتوجد أرقام لهذا السيرفر في الوقت الحالي\n✅ ◐ أعد الضغط علية مجددا او حاول مرة اخرئ.")
                elif msg in ("Insufficient Balance", "No user found."):
                    ctx.answer("عذرا عزيزي المشترك لقد انتهى الرصيد في الموقع تخلى بالصبر سيتم اعادة شحن الموقع قريبا 🙃")
                    ctx.sendd(ctx.admin, "تم إيقاف النقل، إما بسبب تغير api الحساب أو بسبب نقصان الرصيد في الموقع ❌")
                    try:
                        os.unlink("stor/Api.kson")
                    except OSError:
                        pass
                elif num:
                    ctx.edit(
                        f"\n\n🛍 ¦ تم شراء الرقم بنجاح. ✅\n"
                        f"☎️ ¦ الرقم: +{num}\n"
                        f"🎪 ¦ الدولة :{country}\n"
                        f"💭 ¦ الكود:  *Loading*\n"
                        f"🪗 ¦ الحالة: *غير مكتمل ❌*\n"
                        f"💰 ¦ السعر: ₽ : {price_str}\n\n"
                        f"✳️ ¦ تم شراء الرقم بنجاح!\n\n"
                        f"☑️ ¦ إضغط على الرقم لنسخة!\n"
                        f"🧩 ¦ أدخل الرقم في الواتسأب لوصول الكود، ثم أضغط على زر جلب الكود\n",
                        [
                            [{"text": "🪗 ¦ عرض الرقم في واتساب ↖️", "url": f"http://wa.me/{num}"}],
                            [{"text": "💬 ¦ طلب الكود", "callback_data": f"getcode#{num}#{taskid}#super"}],
                            [{"text": "⚠️ ¦ الغاء الرقم", "callback_data": f"bandnumber#{num}#{taskid}#{price_str}#super"}],
                        ],
                    )
                    ctx.sendd(
                        LOG_CHANNEL,
                        f"\n- تم شراء جديد رقم من البوت  ✅.\n"
                        f"☎️ - الرقم: {num}\n"
                        f"🤸‍♂ - التطبيق: {service}\n"
                        f"🎗 - الدوله: {country}\n"
                        f"🆔 - الحساب:  {chat_id}\n"
                        f"🔥 - السعر: {price_str}  ₽\n"
                        f"🎟 - الرصيد المتبقي: {cur_pts - price}\n"
                        f"🏋‍♂ - الايميل : {mail}\n"
                        f"🪗- الموقع: 5sim.net\n",
                    )
                    ensure_dict(ctx.info, cid, web)["check"] = "ban"
                    st_n = ensure_dict(ctx.static, "info", "numbers")
                    st_n["count"] = to_int(st_n.get("count", 0)) + 1
                    st_n["point"] = to_float(st_n.get("point", 0)) + price
                    ctx.save_static()
                    ensure_dict(ctx.point, "members", mail)["point"] = cur_pts - price
                    ctx.save_point()
                    ensure_dict(ctx.info, cid)["checker"] = "stop"
                    ctx.save_info()
        else:
            ctx.answer(f"⚠️ ⌯ لايوجد لديك رصيد كافي لشراء هذا الرقم!\n💰 ⌯ رصيدك المتوفر ⪼ ₽ {cur_pts}")
        return True

    elif list_get(ex, 0) == "getcode" and list_get(ex, 3) == "5sim":
        chartcode = safe_get(f"http://api1.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}&action=getStatus&id={ex[2]}")
        exx = chartcode.split(":")
        if exx[0] == "STATUS_OK" and len(exx) > 1:
            num = ex[1]
            code = exx[1]
            ctx.edit(
                f"✳️ ⁞ تم شراء الرقم بنجاح!\n\n"
                f"☎️ ⁞ الرقم: {num}\n"
                f"💬 ⁞ الكود: {code}\n"
                f"🌀 ⁞ الحالة: مكتملة ✅\n\n"
                f"✅ تم وصول الكود بنجاح. 😉♥️"
            )
            safe_get(f"http://api1.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}&action=setStatus&status=6&id={ex[2]}")
            ctx.static["conum"] = to_int(ctx.static.get("conum", 0)) + 1
            st_u = ensure_dict(ctx.static, cid)
            st_u["conum"] = to_int(st_u.get("conum", 0)) + 1
            st_u["robel"] = to_int(st_u.get("robel", 0)) + 1
            ctx.save_static()
            ensure_dict(ctx.info, cid).pop("checker", None)
            ctx.save_info()
            ch_d = ensure_dict(ctx.chart, cid)
            nums_list = ch_d.get("numbers")
            if not isinstance(nums_list, list):
                nums_list = []
            nums_list.append(code)
            ch_d["numbers"] = nums_list
            ctx.save_chart()
        else:
            ctx.answer("لم يصل الكود يرجى المحاولة بعد 5 ثواني")
        return True

    elif list_get(ex, 0) == "getcode" and list_get(ex, 3) == "man":
        man = safe_get(f"http://api.sms-man.com/stubs/handler_api.php?action=getStatus&api_key={API_KEY_SMS_MAN}&id={ex[2]}")
        if man in ("STATUS_WAIT_CODE", "STATUS_WAIT_RETRY"):
            ctx.answer("لم يصل الكود يرجى المحاولة بعد 5 ثواني")
        elif man == "STATUS_CANCEL":
            ctx.answer("انتهت مهلة الرقم حاول مرة أخرى")
        else:
            sms = man.split(":")
            num = ex[1]
            code = list_get(sms, 1)
            if not code:
                ctx.answer("لم يصل الكود الى الآن تأكد من ان الرقم غير محظور او تم استخدامه")
            else:
                ctx.edit(
                    f"✳️ ⁞ تم شراء الرقم بنجاح!\n       \n"
                    f"☎️ ⁞ الرقم: {num}\n"
                    f"💬 ⁞ الكود: {code}\n"
                    f"🌀 ⁞ الحالة: مكتملة ✅\n\n\n"
                    f"✅ تم وصول الكود بنجاح. 😉♥️"
                )
                safe_get(f"http://api.sms-man.com/stubs/handler_api.php?action=setStatus&api_key={API_KEY_SMS_MAN}&id={ex[2]}&status=6")
                ctx.static["conum"] = to_int(ctx.static.get("conum", 0)) + 1
                st_u = ensure_dict(ctx.static, cid)
                st_u["conum"] = to_int(st_u.get("conum", 0)) + 1
                st_u["robel"] = to_int(st_u.get("robel", 0)) + 1
                ctx.save_static()
                ch_d = ensure_dict(ctx.chart, cid)
                nums_list = ch_d.get("numbers")
                if not isinstance(nums_list, list):
                    nums_list = []
                nums_list.append(code)
                ch_d["numbers"] = nums_list
                ctx.save_chart()
                ensure_dict(ctx.info, cid).pop("checker", None)
                ctx.save_info()
        return True

    elif list_get(ex, 0) == "getcode" and list_get(ex, 3) == "super":
        url = f"https://www.supersms.ml/api/getcode?taskid={ex[2]}&secret_key={API_KEY_SUPER}"
        sup = safe_get_json(url)
        if not isinstance(sup, dict):
            sup = {}
        mes = sup.get("message", "")
        if mes == "SMS not yet received. Try again!":
            ctx.answer("لم يصل الكود يرجى المحاولة بعد 5 ثواني")
        elif mes == "Task ID is invalid.":
            ctx.answer("انتهت مهلة الرقم حاول مرة أخرى")
        else:
            num = sup.get("phone", "")
            code = sup.get("code")
            if not code:
                ctx.answer("لم يصل الكود الى الآن تأكد من ان الرقم غير محظور او تم استخدامه")
            else:
                ctx.edit(
                    f"✳️ ⁞ تم شراء الرقم بنجاح!\n"
                    f"☎️ ⁞ الرقم: {num}\n"
                    f"💬 ⁞ الكود: {code}\n"
                    f"🌀 ⁞ الحالة: مكتملة ✅\n"
                    f"💰 ⁞ السعر: ₽ {ex[2]}\n\n"
                    f"✅ تم وصول الكود بنجاح. 😉♥️"
                )
                ctx.static["conum"] = to_int(ctx.static.get("conum", 0)) + 1
                st_u = ensure_dict(ctx.static, cid)
                st_u["conum"] = to_int(st_u.get("conum", 0)) + 1
                st_u["robel"] = to_int(st_u.get("robel", 0)) + 1
                ctx.save_static()
                ch_d = ensure_dict(ctx.chart, cid)
                nums_list = ch_d.get("numbers")
                if not isinstance(nums_list, list):
                    nums_list = []
                nums_list.append(code)
                ch_d["numbers"] = nums_list
                ctx.save_chart()
                ensure_dict(ctx.info, cid).pop("checker", None)
                ctx.save_info()
        return True

    elif list_get(ex, 0) == "bandnumber" and list_get(ex, 4) == "5sim":
        sim5 = safe_get(f"http://api1.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}&action=getStatus&id={ex[2]}")
        exx = sim5.split(":")
        if exx[0] == "STATUS_OK" and len(exx) > 1:
            num = ex[1]
            code = exx[1]
            ctx.edit(f"لم يتم الحظر لانك طلبت الكود وتم استلامه في الموقع الرقم : {num} \nالكود : {code} \nالحالة مكتملة")
            safe_get(f"http://api1.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}&action=setStatus&status=6&id={ex[2]}")
            ctx.static["conum"] = to_int(ctx.static.get("conum", 0)) + 1
            ensure_dict(ctx.static, cid)["conum"] = to_int(get_nested(ctx.static, cid, "conum", default=0)) + 1
            ctx.save_static()
            ensure_dict(ctx.info, cid).pop("checker", None)
            ctx.save_info()
        else:
            ctx.edit("تم الحظر بنجاح وتمت استعادة اموالك ", home)
            cur = to_float(get_nested(ctx.point, "members", mail, "point", default=0))
            ensure_dict(ctx.point, "members", mail)["point"] = cur + to_float(ex[3])
            ctx.save_point()
            safe_get(f"http://api1.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}&action=setStatus&status=8&id={ex[2]}")
            ctx.static["unconum"] = to_int(ctx.static.get("unconum", 0)) + 1
            ensure_dict(ctx.static, cid)["unconum"] = to_int(get_nested(ctx.static, cid, "unconum", default=0)) + 1
            ctx.save_static()
            ensure_dict(ctx.info, cid).pop("checker", None)
            ctx.save_info()
        return True

    elif list_get(ex, 0) == "bandnumber" and list_get(ex, 4) == "super":
        url = f"https://www.supersms.ml/api/getcode?taskid={ex[2]}&secret_key={API_KEY_SUPER}"
        sup = safe_get_json(url)
        if not isinstance(sup, dict):
            sup = {}
        if sup.get("code") is not None:
            num = sup.get("phone", "")
            code = sup.get("code", "")
            ctx.edit(f"لم يتم الحظر لانك طلبت الكود وتم استلامه في الموقع الرقم : {num} \nالكود : {code} \nالحالة مكتملة")
            safe_get(f"http://api1.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}&action=setStatus&status=6&id={ex[2]}")
            ctx.static["conum"] = to_int(ctx.static.get("conum", 0)) + 1
            ensure_dict(ctx.static, cid)["conum"] = to_int(get_nested(ctx.static, cid, "conum", default=0)) + 1
            ctx.save_static()
            ensure_dict(ctx.info, cid).pop("checker", None)
            ctx.save_info()
        else:
            ctx.edit("تم الحظر بنجاح وتمت استعادة اموالك ", home)
            cur = to_float(get_nested(ctx.point, "members", mail, "point", default=0))
            ensure_dict(ctx.point, "members", mail)["point"] = cur + to_float(ex[3])
            ctx.save_point()
            safe_get(f"https://www.supersms.ml/api/releasenumber?secret_key={API_KEY_SUPER}&phone={ex[1]}")
            ctx.static["unconum"] = to_int(ctx.static.get("unconum", 0)) + 1
            ensure_dict(ctx.static, cid)["unconum"] = to_int(get_nested(ctx.static, cid, "unconum", default=0)) + 1
            ctx.save_static()
            ensure_dict(ctx.info, cid).pop("checker", None)
            ctx.save_info()
        return True

    elif list_get(ex, 0) == "bandnumber" and list_get(ex, 4) == "man":
        man = safe_get(f"http://api.sms-man.com/stubs/handler_api.php?action=getStatus&api_key={API_KEY_SMS_MAN}&id={ex[2]}")
        sms = man.split(":")
        num = ex[1]
        code = list_get(sms, 1)
        if code:
            ctx.edit(f"لم يتم الحظر لانك طلبت الكود وتم استلامه في الموقع الرقم : {num} \nالكود : {code} \nالحالة مكتملة")
            safe_get(f"http://api.sms-man.com/stubs/handler_api.php?action=setStatus&api_key={API_KEY_SMS_MAN}&id={ex[2]}&status=6")
            ctx.static["conum"] = to_int(ctx.static.get("conum", 0)) + 1
            ensure_dict(ctx.static, cid)["conum"] = to_int(get_nested(ctx.static, cid, "conum", default=0)) + 1
            ctx.save_static()
            ensure_dict(ctx.info, cid).pop("checker", None)
            ctx.save_info()
        else:
            ctx.edit("تم الحظر بنجاح وتمت استعادة اموالك ", home)
            cur = to_float(get_nested(ctx.point, "members", mail, "point", default=0))
            ensure_dict(ctx.point, "members", mail)["point"] = cur + to_float(ex[3])
            ctx.save_point()
            safe_get(f"http://api.sms-man.com/stubs/handler_api.php?action=setStatus&api_key={API_KEY_SMS_MAN}&id={ex[2]}&status=8")
            ctx.static["unconum"] = to_int(ctx.static.get("unconum", 0)) + 1
            ensure_dict(ctx.static, str(mail))["unconum"] = to_int(get_nested(ctx.static, str(mail), "unconum", default=0)) + 1
            ctx.save_static()
            ensure_dict(ctx.info, cid).pop("checker", None)
            ctx.save_info()
        return True

    elif data == "market_cards":
        keyboard_rows = [[
            {"text": "الــكود 📩", "callback_data": "card_price"},
            {"text": "لسعـــر💲", "callback_data": "card_amount"},
            {"text": "الــكمية 📮", "callback_data": "elias"},
        ]]
        cards = ctx.numbers.get("cards", {})
        if isinstance(cards, dict):
            for code, card in cards.items():
                if code and isinstance(card, dict):
                    amount = card.get("amount", "")
                    price = card.get("price", "")
                    cod = (code[:-6] if len(code) > 6 else "") + "••••"
                    keyboard_rows.append([
                        {"text": f"{cod}", "callback_data": "nothing"},
                        {"text": f"{price} ₽", "callback_data": "nothing"},
                        {"text": f"{amount}", "callback_data": f"buycard#{price}#{amount}#{code}"},
                    ])
        keyboard_rows.append([
            {"text": "تحديث الصفحة 🔂", "callback_data": "market_cards"},
            {"text": "القائمة الرئيسية 🏡", "callback_data": "home"},
        ])
        bot("editmessagetext", {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": (
                "🛄 إليك متجر الكروت الجاهزة الشحن الخاص بالبوت\n"
                "⁉️ يمكنك شراء الكرت وشحنه في حساب آخر ♻️\n"
                "✳️ هذا المتجر مخصص لبيع كروت الشحن فقط ✔️"
            ),
            "reply_markup": json.dumps({"inline_keyboard": keyboard_rows}, ensure_ascii=False),
        })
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

    elif data == "cCard":
        cards = get_nested(ctx.chart, cid, "cards")
        if cards:
            cards_txt = "".join(f"`{val}`\n" for val in cards)
            ctx.edit(f"سجل الكروت الذي قمت بشحنها  \n {cards_txt}")
        else:
            ctx.answer("أنت لم تقم بشحن كرت الى الآن 🤔🤔")
        return True

    elif data == "cNumber":
        nums = get_nested(ctx.chart, cid, "numbers")
        if nums:
            nums_txt = "".join(f"`{val}`\n" for val in nums)
            ctx.edit(f"سجل الأرقام الذي قمت بشرائها \n {nums_txt}")
        else:
            ctx.answer("❌ لا يوجد سجل لك! 👌 لم تقم بشراء أي رقم حتى الآن")
        return True

    elif data == "cCardBuy":
        buycards = get_nested(ctx.chart, cid, "buycards")
        if buycards:
            bc_txt = "".join(f"`{val}`\n" for val in buycards)
            ctx.edit(f"سجل الكروت الذي قمت بشرائها \n {bc_txt}")
        else:
            ctx.answer("❌ لا يوجد سجل لك! 👌 لم تقم بشراء أي كرت حتى الآن")
        return True

    return False
