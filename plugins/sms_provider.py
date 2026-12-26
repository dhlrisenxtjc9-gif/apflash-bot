# حقوق المطور: الـمـطـور زيڪو الأسـطـورة♕•™
"""وحدة الربط المخفي بمصدر الأرقام (Server-Side Only)."""

import json
import os
import time
import urllib.parse

from config import SMS_PROVIDER_CONFIG
from plugins.services import get_all_services_catalog, get_country_provider_id
from set_module import DB_DIR, http_get_raw

_CACHE_FILE = os.path.join(DB_DIR, "provider_cache.json")


def provider_cfg(db=None) -> dict:
    cfg = dict(SMS_PROVIDER_CONFIG) if isinstance(SMS_PROVIDER_CONFIG, dict) else {}
    if db is not None:
        overrides = db.get("provider_runtime", {})
        if isinstance(overrides, dict):
            if str(overrides.get("api_key", "")).strip():
                cfg["api_key"] = str(overrides["api_key"]).strip()
            if str(overrides.get("base_url", "")).strip():
                cfg["base_url"] = str(overrides["base_url"]).strip()
            if overrides.get("usd_rate_from_provider") is not None:
                try:
                    rate = float(overrides["usd_rate_from_provider"])
                    if rate > 0:
                        cfg["usd_rate_from_provider"] = rate
                except Exception:
                    pass
            if overrides.get("profit_margin_percent") is not None:
                try:
                    cfg["profit_margin_percent"] = float(overrides["profit_margin_percent"])
                except Exception:
                    pass
            if overrides.get("profit_fixed_usd") is not None:
                try:
                    cfg["profit_fixed_usd"] = float(overrides["profit_fixed_usd"])
                except Exception:
                    pass
            if "enabled" in overrides:
                cfg["enabled"] = bool(overrides["enabled"])
    return cfg


def provider_mask_key(key: str) -> str:
    key = (key or "").strip()
    length = len(key)
    if length == 0:
        return "غير مُعيّن"
    if length <= 8:
        return "*" * length
    return key[:4] + ("*" * max(4, length - 8)) + key[-4:]


def provider_is_configured(db=None) -> bool:
    cfg = provider_cfg(db)
    return bool(
        cfg.get("enabled")
        and cfg.get("base_url")
        and str(cfg.get("api_key", "")).strip()
    )


def provider_call(params: dict, db=None) -> dict:
    cfg = provider_cfg(db)
    if not provider_is_configured(db):
        return {"ok": False, "code": "NOT_CONFIGURED", "body": ""}
    q = dict(params)
    q["api_key"] = cfg["api_key"]
    sep = "&" if "?" in cfg["base_url"] else "?"
    url = f"{cfg['base_url']}{sep}{urllib.parse.urlencode(q)}"
    timeout = max(5, int(cfg.get("timeout", 20)))
    res = http_get_raw(url, timeout)
    if not res["ok"]:
        return {"ok": False, "code": "CONNECTION_ERROR", "body": ""}
    return {"ok": True, "code": "OK", "body": res["body"].strip()}


def provider_apply_margin(raw_cost: float, db=None) -> float:
    cfg = provider_cfg(db)
    rate = max(0.0001, float(cfg.get("usd_rate_from_provider", 1.0)))
    usd_cost = raw_cost * rate
    margin_pct = max(0.0, float(cfg.get("profit_margin_percent", 25)))
    fixed_add = max(0.0, float(cfg.get("profit_fixed_usd", 0.15)))
    with_pct = usd_cost * (1 + (margin_pct / 100.0))
    final = max(with_pct, usd_cost + fixed_add)
    return round(max(0.10, final), 2)


def provider_get_balance(db=None) -> dict:
    if not provider_is_configured(db):
        return {
            "ok": False,
            "error": "لم يتم إدخال مفتاح API بعد. اضغط زر (🔑 إدخال مفتاح API) داخل لوحة المصدر.",
        }
    res = provider_call({"action": "getBalance"}, db)
    if not res["ok"]:
        return {"ok": False, "error": "تعذر الاتصال بالمصدر حالياً."}
    body = res["body"]
    if body.startswith("ACCESS_BALANCE:"):
        try:
            bal = float(body.split(":", 1)[1].strip())
            return {"ok": True, "balance": bal}
        except Exception:
            pass
    if "BAD_KEY" in body.upper():
        return {"ok": False, "error": "مفتاح API غير صحيح، يرجى تحديثه من داخل البوت."}
    return {"ok": False, "error": "تعذر قراءة الرصيد حالياً."}


def provider_clear_cache() -> None:
    if os.path.exists(_CACHE_FILE):
        try:
            os.remove(_CACHE_FILE)
        except Exception:
            pass


def provider_get_prices(calling_code: str, db=None, force_refresh: bool = False) -> dict:
    if not provider_is_configured(db):
        return {}
    country_id = get_country_provider_id(calling_code)
    if country_id is None:
        return {}

    cfg = provider_cfg(db)
    ttl = max(30, int(cfg.get("cache_ttl", 180)))
    cache = {}
    if os.path.exists(_CACHE_FILE):
        try:
            with open(_CACHE_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                if isinstance(loaded, dict):
                    cache = loaded
        except Exception:
            cache = {}

    c_key = str(country_id)
    if not force_refresh and c_key in cache:
        entry = cache[c_key]
        if (time.time() - int(entry.get("ts", 0))) < ttl and isinstance(entry.get("data"), dict):
            return entry["data"]

    res = provider_call({"action": "getPrices", "country": country_id}, db)
    if not res["ok"] or not res["body"]:
        return cache.get(c_key, {}).get("data", {})

    try:
        data = json.loads(res["body"])
    except Exception:
        return {}
    if not isinstance(data, dict):
        return {}

    country_data = data.get(c_key) or data.get(country_id) or {}
    if not isinstance(country_data, dict):
        return {}

    parsed = {}
    for svc_code, info in country_data.items():
        if not isinstance(info, dict):
            continue
        try:
            count = max(0, int(info.get("count", 0)))
            raw_cost = float(info.get("cost", 0))
        except Exception:
            continue
        if raw_cost > 0:
            parsed[svc_code] = {
                "count": count,
                "cost": raw_cost,
                "price": provider_apply_margin(raw_cost, db),
            }

    cache[c_key] = {"ts": int(time.time()), "data": parsed}
    try:
        with open(_CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False)
    except Exception:
        pass
    return parsed


def provider_get_service_offers(calling_code: str, country_info: dict, local_tg_accounts: list, db=None) -> dict:
    catalog = get_all_services_catalog()
    live_prices = provider_get_prices(calling_code, db)
    try:
        base_price = max(0.30, float(country_info.get("price", 1.50)))
    except Exception:
        base_price = 1.50
    local_tg_count = len(local_tg_accounts or [])
    offers = {}

    for code, svc in catalog.items():
        live = live_prices.get(code)
        factor = float(svc.get("price_factor", 1.0))
        fallback_price = round(max(0.30, base_price * factor), 2)

        price = float(live["price"]) if live is not None else fallback_price
        live_count = int(live["count"]) if live is not None else 0
        local_count = local_tg_count if code == "tg" else 0
        total_count = local_count + live_count

        if local_count > 0:
            availability = "local"
        elif live_count > 0:
            availability = "instant"
        else:
            availability = "request"

        offers[code] = {
            "code": code,
            "name": svc["name"],
            "emoji": svc["emoji"],
            "price": price,
            "count": total_count,
            "local_count": local_count,
            "live_count": live_count,
            "availability": availability,
            "duration_min": int(svc.get("duration_min", 20)),
            "requirements": svc.get("requirements", []),
        }
    return offers


def provider_get_number(calling_code: str, service_code: str, db=None) -> dict:
    if not provider_is_configured(db):
        return {"ok": False, "error": "NOT_CONFIGURED"}
    country_id = get_country_provider_id(calling_code)
    if country_id is None:
        return {"ok": False, "error": "UNSUPPORTED_COUNTRY"}

    res = provider_call(
        {"action": "getNumber", "service": service_code, "country": country_id},
        db,
    )
    if not res["ok"]:
        return {"ok": False, "error": "TEMP_UNAVAILABLE"}

    body = res["body"]
    if body.startswith("ACCESS_NUMBER:"):
        parts = body.split(":", 2)
        if len(parts) == 3 and parts[1].strip() and parts[2].strip():
            return {
                "ok": True,
                "activation_id": parts[1].strip(),
                "phone_number": parts[2].strip().lstrip("+"),
            }
    if "NO_NUMBERS" in body:
        return {"ok": False, "error": "NO_NUMBERS"}
    return {"ok": False, "error": "TEMP_UNAVAILABLE"}


def provider_get_status(activation_id: str, db=None) -> dict:
    if not provider_is_configured(db):
        return {"state": "ERROR", "code": ""}
    res = provider_call({"action": "getStatus", "id": activation_id}, db)
    if not res["ok"]:
        return {"state": "WAITING", "code": ""}
    body = res["body"]
    if body.startswith("STATUS_OK:"):
        return {"state": "CODE", "code": body.split(":", 1)[1].strip()}
    if body.startswith("STATUS_WAIT_RETRY:") or body in ("STATUS_WAIT_CODE", "STATUS_WAIT_RESEND"):
        return {"state": "WAITING", "code": ""}
    if body == "STATUS_CANCEL":
        return {"state": "CANCELLED", "code": ""}
    return {"state": "WAITING", "code": ""}


def provider_request_resend(activation_id: str, db=None) -> bool:
    return provider_set_status(activation_id, 3, db)


def provider_set_status(activation_id: str, status: int, db=None) -> bool:
    if not provider_is_configured(db):
        return False
    res = provider_call({"action": "setStatus", "id": activation_id, "status": status}, db)
    body = res.get("body", "")
    return res["ok"] and any(
        tok in body
        for tok in ("ACCESS_CANCEL", "ACCESS_ACTIVATION", "ACCESS_RETRY_GET", "ACCESS_READY")
    )
