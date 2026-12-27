# -*- coding: utf-8 -*-
"""
Asees Telegram Bot - app.py
نقطة التشغيل الرئيسية المتوافقة مع جميع الاستضافات:
1) Webhook (Render / Railway / Heroku / Fly.io / PythonAnywhere / cPanel / VPS):
   gunicorn app:app
2) Polling (استضافات البوتات / Pterodactyl / VPS / جهاز محلي):
   python3 app.py --polling
   أو عبر متغير البيئة: RUN_MODE=polling
"""
import os
import sys
import time

from flask import Flask, jsonify, request

from control import bot, ensure_dirs, handle_update

ensure_dirs()
app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def webhook():
    if request.method == "POST":
        update = request.get_json(silent=True) or {}
        try:
            handle_update(update)
        except Exception as e:
            print(f"[UPDATE ERROR] {e}")
        return "OK", 200
    return jsonify({"status": "running", "bot": "Asees Python Bot"}), 200


@app.route("/webhook", methods=["POST"])
def webhook_alt():
    update = request.get_json(silent=True) or {}
    try:
        handle_update(update)
    except Exception as e:
        print(f"[UPDATE ERROR] {e}")
    return "OK", 200


@app.route("/set_webhook", methods=["GET"])
def set_webhook_route():
    url = request.args.get("url") or os.environ.get("WEBHOOK_URL", "")
    if not url:
        return jsonify({"ok": False, "error": "Provide ?url=https://your-domain/"}), 400
    res = bot("setWebhook", {"url": url})
    return jsonify(res), 200


@app.route("/health", methods=["GET"])
def health():
    return "OK", 200


def run_polling() -> None:
    print("Starting Asees Bot in polling mode...")
    bot("deleteWebhook", {})
    offset = 0
    while True:
        try:
            res = bot("getUpdates", {"offset": offset, "timeout": 30})
            if isinstance(res, dict) and res.get("ok"):
                for upd in res.get("result", []):
                    offset = max(offset, int(upd.get("update_id", 0)) + 1)
                    try:
                        handle_update(upd)
                    except Exception as e:
                        print(f"[UPDATE ERROR] {e}")
            else:
                time.sleep(2)
        except KeyboardInterrupt:
            print("Stopped.")
            break
        except Exception as e:
            print(f"[POLLING ERROR] {e}")
            time.sleep(3)


if __name__ == "__main__":
    mode = os.environ.get("RUN_MODE", "").lower()
    if "--polling" in sys.argv or mode == "polling":
        run_polling()
    else:
        port = int(os.environ.get("PORT", "5000"))
        app.run(host="0.0.0.0", port=port)
