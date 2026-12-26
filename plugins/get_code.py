# حقوق المطور: الـمـطـور زيڪو الأسـطـورة♕•™
"""وحدة التعامل مع جلسات MTProto وجلب كود التفعيل (يدعم Telethon اختيارياً عند تثبيته)."""

import asyncio
import re

from config import BOT_CONFIG

MT_API_ID = int(BOT_CONFIG.get("api_id", 1724716))
MT_API_HASH = str(BOT_CONFIG.get("api_hash", "00b2d8f59c12c1b9a4bc63b70b461b2f"))


def load_telethon() -> bool:
    try:
        import telethon  # noqa: F401
        return True
    except Exception:
        return False


def _run_async(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


def get_code(session: str) -> str:
    """جلب كود التفعيل من رسائل تليجرام (777000)."""
    if not session or not load_telethon():
        return "لم يتم العثور"

    async def _fetch():
        from telethon import TelegramClient
        from telethon.sessions import StringSession

        sess_obj = StringSession(session) if len(session) > 100 and not session.endswith(".session") else session
        client = TelegramClient(sess_obj, MT_API_ID, MT_API_HASH)
        await client.connect()
        try:
            msgs = await client.get_messages(777000, limit=3)
            for m in msgs:
                text = m.message or ""
                found = re.search(r"\b(\d{5})\b", text)
                if found:
                    return found.group(1)
        finally:
            await client.disconnect()
        return "لم يتم العثور"

    try:
        return _run_async(_fetch())
    except Exception:
        return "لم يتم العثور"


def change_password(session: str, old_password: str, new_password: str) -> bool:
    if not load_telethon():
        return False

    async def _run():
        from telethon import TelegramClient
        from telethon.sessions import StringSession

        sess_obj = StringSession(session) if len(session) > 100 and not session.endswith(".session") else session
        client = TelegramClient(sess_obj, MT_API_ID, MT_API_HASH)
        await client.connect()
        try:
            await client.edit_2fa(current_password=old_password, new_password=new_password)
            return True
        finally:
            await client.disconnect()

    try:
        return bool(_run_async(_run()))
    except Exception:
        return False


def enable_password(session: str, new_password: str) -> bool:
    if not load_telethon():
        return False

    async def _run():
        from telethon import TelegramClient
        from telethon.sessions import StringSession

        sess_obj = StringSession(session) if len(session) > 100 and not session.endswith(".session") else session
        client = TelegramClient(sess_obj, MT_API_ID, MT_API_HASH)
        await client.connect()
        try:
            await client.edit_2fa(new_password=new_password)
            return True
        finally:
            await client.disconnect()

    try:
        return bool(_run_async(_run()))
    except Exception:
        return False


def count_ses(session: str):
    if not load_telethon():
        return "مكتبة telethon غير مثبتة (ثبّتها عبر: pip install telethon)"

    async def _run():
        from telethon import TelegramClient
        from telethon.sessions import StringSession
        from telethon.tl.functions.account import GetAuthorizationsRequest
        from telethon.tl.functions.auth import ResetAuthorizationsRequest

        sess_obj = StringSession(session) if len(session) > 100 and not session.endswith(".session") else session
        client = TelegramClient(sess_obj, MT_API_ID, MT_API_HASH)
        await client.connect()
        try:
            try:
                await client(ResetAuthorizationsRequest())
            except Exception:
                pass
            auths = await client(GetAuthorizationsRequest())
            return [getattr(a, "device_model", "Unknown") for a in getattr(auths, "authorizations", [])]
        finally:
            await client.disconnect()

    try:
        return _run_async(_run())
    except Exception as e:
        return str(e)


def mtproto_send_code(phone_number: str, session_file: str) -> dict:
    if not load_telethon():
        return {"ok": False, "error": "TELETHON_MISSING"}

    async def _run():
        from telethon import TelegramClient

        client = TelegramClient(session_file, MT_API_ID, MT_API_HASH)
        await client.connect()
        try:
            res = await client.send_code_request(phone_number)
            return {"ok": True, "phone_code_hash": res.phone_code_hash}
        finally:
            await client.disconnect()

    try:
        return _run_async(_run())
    except Exception as e:
        msg = str(e)
        if "PHONE_NUMBER_INVALID" in msg.upper():
            return {"ok": False, "error": "PHONE_NUMBER_INVALID"}
        if "API_ID_INVALID" in msg.upper():
            return {"ok": False, "error": "API_ID_INVALID"}
        return {"ok": False, "error": msg}


def mtproto_complete_login(session_file: str, code: str, password: str = None, phone_number: str = "", phone_code_hash: str = "") -> dict:
    if not load_telethon():
        return {"ok": False, "error": "TELETHON_MISSING"}

    async def _run():
        from telethon import TelegramClient

        client = TelegramClient(session_file, MT_API_ID, MT_API_HASH)
        await client.connect()
        try:
            if password is not None:
                await client.sign_in(password=password)
            else:
                await client.sign_in(phone=phone_number, code=code, phone_code_hash=phone_code_hash)
            return {"ok": True, "session": session_file}
        finally:
            await client.disconnect()

    try:
        return _run_async(_run())
    except Exception as e:
        msg = str(e)
        if "SESSION_PASSWORD_NEEDED" in msg.upper() or "TWO-STEPS" in msg.upper():
            return {"ok": False, "error": "SESSION_PASSWORD_NEEDED"}
        if "PHONE_CODE_INVALID" in msg.upper():
            return {"ok": False, "error": "PHONE_CODE_INVALID"}
        if "PHONE_CODE_EXPIRED" in msg.upper():
            return {"ok": False, "error": "PHONE_CODE_EXPIRED"}
        if "PASSWORD_HASH_INVALID" in msg.upper():
            return {"ok": False, "error": "PASSWORD_HASH_INVALID"}
        return {"ok": False, "error": msg}
