# -*- coding: utf-8 -*-
"""
Asees Telegram Bot - wak.py
تحويل كامل من wak.php إلى Python 3 دون تغيير المنطق أو النصوص.
"""
import re

from control import (
    BotContext,
    bot,
    ensure_dict,
    get_nested,
    is_numeric,
    read_text,
    to_float,
    write_text,
)


def handle(ctx: BotContext) -> bool:
    if not ctx.update:
        return False

    home = [[{"text": "القائمة الرئيسية", "callback_data": "home"}]]
    chat_id = ctx.chat_id
    cid = ctx.chat_id_str
    text = ctx.text
    data = ctx.data
    fname = ctx.fname
    mode = get_nested(ctx.info, cid, "mode")

    if text == "/admin":
        ctx.send(
            "اهلا وسهلا بك عزيزي المطورالاوامر امامك اختر ماتريد",
            [
                [{"text": " تقييد عضو 🔧", "callback_data": "ban"}],
                [{"text": "فك تقييد عضو 🔧", "callback_data": "unban"}],
                [{"text": "اضافة رصيد 💲", "callback_data": "addpoint"}],
            ],
        )
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        return True

    elif data == "home2":
        ctx.edit(
            "اهلا وسهلا بك عزيزي المطورالاوامر امامك اختر ماتريد",
            [
                [{"text": " تقييد عضو 🔧", "callback_data": "ban"}],
                [{"text": "فك تقييد عضو 🔧", "callback_data": "unban"}],
                [{"text": "اضافة رصيد 💲", "callback_data": "addpoint"}],
            ],
        )
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        return True

    elif data == "addpoint":
        ctx.edit(
            "✅ | يمكنك الأن تحويل رصيد من حسابك الئ حساب شخص أخر بشكل مباشر .\n"
            "👨‍✈️ | عمولة التحويل:  0%.\n"
            "⚠️ | أقل مبلغ للتحويل:  20.00✅.\n\n"
            "✳️ | هل تريد تحويل رصيد الئ حساب أخر؟",
            [
                [
                    {"text": "تأكيد ✅", "callback_data": "continue2"},
                    {"text": "الإلغاء والرجوع ⛔", "callback_data": "home"},
                ]
            ],
        )
        return True

    elif data == "continue2":
        mail = get_nested(ctx.check, cid, "mail")
        pts = to_float(get_nested(ctx.point, "members", mail, "point", default=0))
        if pts > 20:
            ctx.edit("حسنا قم بإرسال ايدي الشخص", home)
            ensure_dict(ctx.info, cid)["mode"] = "send2"
            ctx.save_info()
        else:
            bot("answercallbackquery", {
                "callback_query_id": ctx.calid,
                "text": "رصيدك لا يكفي لهذه العملية",
                "show_alert": True,
            })
        return True

    elif is_numeric(text) and mode == "send2":
        chartchat = bot("getchat", {"chat_id": text}).get("ok")
        if chartchat:
            ctx.send("حسنا قم بإرسال النقاط الآن")
            ensure_dict(ctx.info, cid)["mode"] = "point2"
            ensure_dict(ctx.info, cid)["idm"] = text
            ctx.save_info()
        else:
            ctx.send("هذا المستخدم غير موجود في البوت أو أنه قام بحظره")
        return True

    elif is_numeric(text) and mode == "point2":
        amount = to_float(text)
        if amount > 20:
            mail = get_nested(ctx.check, cid, "mail")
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
                f"تم التحويل بنجاح ✅\n\n"
                f"📟 المرسل : {fname}\n"
                f"🧭 المستلم : [{idm}](tg://user?id={idm})\n"
                f"💵 المبلغ المحول : {text}\n"
                f"💰 الرصيد المتبقي : {last}\n"
                f"==================="
            )
            ctx.sendd(
                idm,
                f"\n🔄 - تم إعادة شحن حسابك بمبلغ ₽ {text}  روبل. ✅\n"
                f"🎁 - بواسطة الوكيل:[{fname}](tg://user?id={chat_id}) 🤎.\n",
            )
            ensure_dict(ctx.info, cid)["idm"] = None
            ensure_dict(ctx.info, cid)["mode"] = None
            ctx.save_info()
        else:
            ctx.send("عذرا لا يمكنك التحويل برصيد اقل من المسموح به")
        return True

    elif data == "ban":
        ctx.edit("حسنا قم بإرسال ايدي الشخص المراد تقييده", home)
        ensure_dict(ctx.info, cid)["mode"] = "ban"
        ctx.save_info()
        return True

    elif text and re.search(r"[0-9]+", text) and mode == "ban":
        ctx.send("تم تقييد المستخدم", home)
        ctx.sendd(
            text,
            f"\n - تم تقيدك  من استخدم البوت⛔️.\n"
            f"- الدي قام بتقيدك الوكيل:- [{fname}](tg://user?id={chat_id})\n",
        )
        banned = read_text("ban.txt", "").split("\n")
        if text not in banned:
            write_text("ban.txt", text + "\n", append=True)
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        return True

    elif data == "unban":
        ctx.edit("حسنا قم بإرسال ايدي الشخص المراد الغاء تقييده", home)
        ensure_dict(ctx.info, cid)["mode"] = "unban"
        ctx.save_info()
        return True

    elif text and re.search(r"[0-9]+", text) and mode == "unban":
        ban_content = read_text("ban.txt", "")
        if text in ban_content.split("\n"):
            ctx.send("تم الغاء تقييد المستخدم", home)
            ctx.sendd(
                text,
                f"\n - تم الغاء تقيدك من استخدم البوت⛔️.\n"
                f"- الدي قام بالغاء بتقيدك الوكيل:- [{fname}](tg://user?id={chat_id})\n",
            )
            s = ban_content.replace(text + "\n", "")
            write_text("ban.txt", s, append=False)
        ensure_dict(ctx.info, cid)["mode"] = None
        ctx.save_info()
        return True

    return False
