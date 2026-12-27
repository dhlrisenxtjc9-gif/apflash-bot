# -*- coding: utf-8 -*-
"""
Asees Telegram Bot - control.py
تحويل كامل من control.php إلى Python 3 دون تغيير المنطق أو البيانات أو النصوص.
"""
import base64
import hashlib
import json
import os
import random
import re
from typing import Any, Dict, List, Optional

import requests

# ==================== الإعدادات والمفاتيح ====================
TOKEN = os.environ.get("BOT_TOKEN", "9203662009:AAFGqkUQMWSuXYoi5YvmFcWDhGaNaNtDvI4")
API_KEY = TOKEN
ADMIN_ID = int(os.environ.get("ADMIN_ID", "1302618546"))
CHANNEL = "-1001713807557"
CHANNEL_ADMIN = "-1001780566403"
LOG_CHANNEL = "-1001511657264"

# مفاتيح API للموردين
API_KEY_5SIM = os.environ.get("API_KEY_5SIM", "")
API_KEY_SMS_MAN = os.environ.get("API_KEY_SMS_MAN", "")
API_KEY_SUPER = os.environ.get("API_KEY_SUPER", "")
API_KEY_VAK = os.environ.get("API_KEY_VAK", "")
API_KEY_SMS = os.environ.get("API_KEY_SMS", "")

DEF_COIN_URL = 1  # نقاط الرابط الإفتراضية

# ==================== إنشاء المجلدات والملفات الأساسية ====================
def ensure_dirs() -> None:
    os.makedirs("data", exist_ok=True)
    os.makedirs("stor", exist_ok=True)
    os.makedirs("mem", exist_ok=True)
    if not os.path.exists("stat.txt"):
        with open("stat.txt", "w", encoding="utf-8") as f:
            f.write("ايقاف")
    if not os.path.exists("ban.txt"):
        with open("ban.txt", "w", encoding="utf-8") as f:
            f.write("")
    if not os.path.exists("mem/members.txt"):
        with open("mem/members.txt", "w", encoding="utf-8") as f:
            f.write("")


ensure_dirs()

# ==================== دوال مساعدة لمحاكاة PHP بأمان ====================
def load_json(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save(array: Any, file: str = "info") -> None:
    os.makedirs("stor", exist_ok=True)
    with open(f"stor/{file}.json", "w", encoding="utf-8") as f:
        json.dump(array, f, ensure_ascii=False, indent=2)


def done(array: Any, chat_id: Any) -> None:
    os.makedirs("data", exist_ok=True)
    with open(f"data/{chat_id}.json", "w", encoding="utf-8") as f:
        json.dump(array, f, ensure_ascii=False, indent=2)


def read_text(path: str, default: str = "") -> str:
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return default


def write_text(path: str, content: str, append: bool = False) -> None:
    mode = "a" if append else "w"
    with open(path, mode, encoding="utf-8") as f:
        f.write(content)


def get_nested(d: Any, *keys: Any, default: Any = None) -> Any:
    cur = d
    for k in keys:
        if not isinstance(cur, dict):
            return default
        ks = str(k)
        if ks in cur:
            cur = cur[ks]
        elif k in cur:
            cur = cur[k]
        else:
            return default
    return cur


def ensure_dict(d: Dict[str, Any], *keys: Any) -> Dict[str, Any]:
    cur = d
    for k in keys:
        ks = str(k)
        if ks not in cur or not isinstance(cur[ks], dict):
            cur[ks] = {}
        cur = cur[ks]
    return cur


def php_shuffle_substr(chars: str, start: int, length: int) -> str:
    lst = list(chars)
    random.shuffle(lst)
    return "".join(lst)[start:start + length]


def safe_get(url: str, timeout: int = 15) -> str:
    try:
        r = requests.get(url, timeout=timeout)
        return r.text
    except Exception:
        return ""


def safe_get_json(url: str, timeout: int = 15) -> Any:
    try:
        r = requests.get(url, timeout=timeout)
        return r.json()
    except Exception:
        return {}


def is_numeric(val: Any) -> bool:
    if val is None or val == "":
        return False
    try:
        float(str(val))
        return True
    except ValueError:
        return False


def to_float(val: Any, default: float = 0.0) -> float:
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def to_int(val: Any, default: int = 0) -> int:
    try:
        return int(float(val))
    except (TypeError, ValueError):
        return default


def list_get(lst: List[Any], idx: int, default: Any = "") -> Any:
    try:
        return lst[idx]
    except (IndexError, TypeError):
        return default


# ==================== التشفير وفك التشفير ====================
def _derive_key(secret: str = "1") -> bytes:
    # يحاكي مفتاح AES-256 (32 بايت) المستخدم في PHP openssl_encrypt(..., "AES-256-CFB1", 1)
    raw = str(secret).encode("utf-8")
    return raw.ljust(32, b"\x00")[:32]


def encrypt(a: Any) -> str:
    text = str(a).encode("utf-8")
    try:
        from Crypto.Cipher import AES  # type: ignore

        key = _derive_key("1")
        iv = hashlib.sha256(key).digest()[:16]
        cipher = AES.new(key, AES.MODE_CFB, iv=iv, segment_size=8)
        return base64.b64encode(cipher.encrypt(text)).decode("ascii")
    except Exception:
        return base64.urlsafe_b64encode(text).decode("ascii")


def decrypt(tex: Any) -> str:
    if not tex:
        return ""
    s = str(tex)
    try:
        from Crypto.Cipher import AES  # type: ignore

        key = _derive_key("1")
        iv = hashlib.sha256(key).digest()[:16]
        cipher = AES.new(key, AES.MODE_CFB, iv=iv, segment_size=8)
        raw = base64.b64decode(s)
        return cipher.decrypt(raw).decode("utf-8", errors="ignore")
    except Exception:
        try:
            padded = s + "=" * (-len(s) % 4)
            return base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8", errors="ignore")
        except Exception:
            return ""


def jello_append(recent_text: str, mode: str) -> str:
    if not recent_text:
        return ""
    if mode == "en":
        return recent_text.replace("+", "jelPlus").replace("/", "jelSlash")
    elif mode == "de":
        return recent_text.replace("jelPlus", "+").replace("jelSlash", "/")
    return recent_text


# ==================== جداول الدول ====================
NNN: Dict[str, str] = {
    "371": "49", "21": "21", "43": "50", "62": "6", "855": "24", "357": "77",
    "36": "84", "61": "175", "40": "32", "994": "35", "687": "185", "58": "70",
    "52": "54", "504": "88", "258": "80", "250": "140", "265": "137", "244": "76",
    "234": "19", "223": "69", "251": "71", "225": "27", "221": "61", "218": "102",
    "228": "99", "249": "98", "269": "133", "213": "58", "216": "89", "222": "114",
    "27": "31", "992": "143", "975": "158", "995": "128", "98": "57", "856": "25",
    "92": "66", "880": "60", "7": "0", "380": "1", "86": "3", "63": "4", "95": "5",
    "60": "7", "254": "8", "255": "9", "84": "10", "996": "11", "852": "14", "48": "15",
    "20": "21", "853": "20", "261": "17", "91": "22", "353": "23", "509": "26",
    "967": "30", "57": "33", "1": "164", "212": "37", "54": "39", "233": "38",
    "235": "42", "964": "47", "370": "44", "385": "45", "46": "46", "966": "53",
    "66": "52", "886": "55", "34": "56", "90": "62", "386": "59", "420": "63",
    "94": "64", "51": "65", "64": "67", "224": "68", "976": "72", "55": "73",
    "256": "75", "33": "78", "32": "82", "977": "81", "359": "83", "39": "86",
    "595": "87", "670": "91", "506": "93", "971": "95", "591": "92", "263": "96",
    "965": "100", "503": "101", "593": "105", "968": "107", "963": "110", "974": "111",
    "507": "112", "53": "113", "232": "115", "962": "116", "351": "117", "229": "120",
    "501": "124", "30": "129", "973": "145", "231": "135", "81": "182", "211": "177",
    "47": "174", "41": "173", "240": "167", "352": "165", "358": "163", "594": "162",
    "993": "161", "590": "160", "960": "159", "230": "157", "598": "156", "355": "155",
    "241": "154", "961": "153", "226": "152", "686": "186", "56": "151", "242": "150",
    "252": "149", "374": "148",
}

SUP: Dict[str, str] = {
    "93": "AF", "385": "AX", "355": "AL", "213": "DZ", "1": "KY", "244": "AO",
    "54": "AR", "297": "AW", "61": "AU", "43": "AT", "994": "AZ", "973": "BH",
    "880": "BD", "32": "BE", "39": "IT", "81": "JP", "965": "KW", "996": "KG",
    "95": "MM", "968": "OM", "966": "SA", "211": "SS", "963": "JO", "90": "TR",
    "971": "AE", "967": "YE", "66": "TH", "212": "MA", "218": "LY", "44": "GB",
    "20": "EG", "975": "BT", "86": "CN", "682": "CK", "253": "DJ", "852": "HK",
    "98": "IR", "964": "IQ", "670": "TL", "228": "TG", "216": "TN", "974": "QA",
    "63": "PH", "351": "PT", "675": "PG", "501": "PA", "92": "PK", "225": "CI",
    "506": "CR", "291": "ER", "372": "EE", "251": "ET", "500": "FK", "33": " FR",
    "298": "FO", "995": "GE", "49": "DE", "509": "HT", "972": "IL", "60": "MY",
    "960": "MV", "47": "NO", "51": "PE", "677": "SB", "252": "SO", "34": "ES",
    "421": "SK", "386": "SI", "46": "SE", "992": "TJ", "260": "ZM", "263": "ZW",
    "598": "UY", "998": "UZ", "678": "VU", "375": "BY", "238": "CV", "269": "KM",
    "45": "DK", "687": "NC", "21": "EG",
}

KEY_PAD = [1, 2, 3, 4, 5, 6, 7, 8, 9, "♻️", 0, "❌", "✅"]

ASIA = {
    "البحرين 🇧🇭": "973", "الصين 🇨🇳": "86", "كازاخستان 🇰🇿": "+7", "السعودية 🇸🇦": "966",
    "عمان 🇴🇲": "968", "قطر 🇶🇦": "974", "أندونيسيا 🇮🇩": "62", "الكويت 🇰🇼": "965",
    "الأردن 🇯🇴": "962", "نيبال 🇳🇵": "977", "قرغيزستان 🇰🇬": "996", "الهند 🇮🇳": "91",
    "ماليزيا 🇲🇾": "60", "منغوليا 🇲🇳": "974", "سيريلانك 🇱🇰": "94", "باكستان 🇵🇰": "92",
    "أوزبكستان🇺🇿": "998", "العراق 🇮🇶": "964", "أفغانستان 🇦🇫": "93", "الإمارات 🇦🇪": "971",
    "هونغ 🇭🇰": "852", "اليمن 🇾🇪": "967", "ميانمار 🇲🇲": "95", "تايوان 🇹🇼": "886",
    "بنغلاديش🇧🇩": "880", "جورجيا 🇬🇪": "995", "الفلبين 🇵🇭": "63", "كمبوديا 🇰🇭": "855",
    "لاوس 🇱🇦": "856", "تايلاند 🇹🇭": "66", "فيتنام 🇻🇳": "84", "ارمينيا 🇦🇲": "374",
    "المالديف 🇲🇻": "960", "طاجيكستان 🇹🇯": "992", "تركمانستان🇹🇲": "993",
}

AFRICA = {
    "مصر 🇪🇬": "20", "أثيوبيا 🇪🇹": "251", "تونس 🇹🇳": "216", "توجو 🇹🇬": "228",
    "ليبيا 🇱🇾": "218", "كينيا 🇰🇪": "254", "السودان 🇸🇩": "249", "الجزائر 🇩🇿": "213",
    "المغرب 🇲🇦": "212", "موريتانيا 🇲🇷": "222", "الصومال 🇸🇴": "252", "الكاميرون 🇨🇲": "237",
    "ناميبيا 🇳🇦": "264", "انغولا 🇦🇴": "244", "مدغشقر 🇲🇬": "261", "زامبيا 🇿🇲": "260",
    "جزر القمر 🇰🇲": "269", "السنغال 🇸🇳": "221", "ليبيريا 🇱🇷": "231", "مالي 🇲🇱": "223",
    "أوغندا 🇺🇬": "256", "نيجيريا 🇳🇬": "234", "غامبيا 🇬🇲": "220", "ملاوي 🇲🇼": "265",
    "تنزانيا 🇹🇿": "255", "جنوب افريقيا 🇿🇦": "27",
}

ERUB = {
    "استونيا 🇪🇪": "372", "بولندا 🇵🇱": "48", "روسيا 🇷🇺": "7", "البرتغال 🇵🇹": "351",
    "اسبانيا 🇪🇸": "34", "أيرلندا 🇮🇪": "353", "فرنسا 🇫🇷": "33", "قبرص 🇨🇾": "357",
    "تركيا 🇹🇷": "90", "المانيا 🇩🇪": "49", "مولدوفا 🇲🇩": "373", "النرويج 🇳🇴": "47",
    "بلجيكا 🇧🇪": "32", "السويد 🇸🇪": "46", "لاتفيا 🇱🇻": "371", "رومانيا 🇷🇴": "40",
    "هولندا 🇳🇱": "31", "بلغاريا 🇧🇬": "359", "استراليا 🇦🇺": "61", "النمسا 🇦🇹": "43",
}

AMRICA = {
    "فنزويلا 🇻🇪": "58", "كولومبيا 🇨🇴": "57", "امريكا 🇺🇲": "1", "الأرجنتين 🇦🇷": "54",
    "البرازيل 🇧🇷": "55", "بيرو 🇵🇪": "51", "المكسيك 🇲🇽": "52", "بوليفيا 🇧🇴": "391",
    "بابو 🇵🇬": "675", "الإكوادور 🇪🇨": "593", "كندا 🇨🇦": "+1", "باراغواي 🇵🇾": "595",
    "هايتي 🇭🇹": "509", "بنما 🇵🇦": "507", "هندوراس 🇭🇳": "504", "سيلفادور 🇸🇻": "salvador",
    "نيكاراغو 🇳🇮": "505", "كاليدونيا 🇳🇨": "687",
}

ASIA_5SIM = [
    "bahrain", "china", "kazakhstan", "saudiarabia", "oman", "qatar", "indonesia",
    "kuwait", "jordan", "nepal", "kyrgyzstan", "india", "malaysia", "mongolia",
    "srilanka", "pakistan", "uzbekistan", "iraq", "afghanistan", "uae", "hongkong",
    "yemen", "myanmar", "taiwan", "bangladesh", "georgia", "philippines", "cambodia",
    "laos", "thailand", "vietnam", "armenia", "maldives", "tajikistan", "turkmenistan",
]
AFRICA_5SIM = [
    "egypt", "ethiopia", "tunisia", "togo", "libya", "kenya", "sudan", "algeria",
    "morocco", "mauritania", "somalia", "cameroon", "namibia", "angola", "madagascar",
    "zambia", "comoros", "senegal", "liberia", "mali", "uganda", "nigeria", "gambia",
    "malawi", "tanzania", "southafrica",
]
ERUB_5SIM = [
    "estonia", "poland", "russia", "portugal", "spain", "ireland", "france", "cyprus",
    "turkey", "germany", "moldova", "norway", "belgium", "sweden", "latvia", "romania",
    "netherlands", "bulgaria", "australia", "austria",
]
AMRICA_5SIM = [
    "venezuela", "colombia", "usa", "argentina", "brazil", "peru", "mexico", "bolivia",
    "papuanewguinea", "ecuador", "canada", "paraguay", "haiti", "banama", "honduras",
    "salvador", "nicaragua", "newcaledonia",
]

ERUB_SMS = ["34", "15", "0", "117", "56", "23", "78", "77", "62", "43", "85", "174", "82", "46", "49", "32", "48", "83", "175", "50"]
AMRICA_SMS = ["70", "33", "187", "39", "73", "65", "54", "92", "79", "105", "36", "87", "26", "112", "88", "101", "90", "185"]
AFRICA_SMS = ["21", "71", "89", "99", "102", "8", "98", "58", "37", "114", "149", "41", "138", "76", "17", "147", "133", "61", "135", "69", "75", "19", "28", "137", "9", "31"]
ASIA_SMS = ["145", "3", "2", "53", "107", "111", "6", "100", "116", "81", "11", "22", "7", "72", "64", "66", "40", "47", "74", "95", "14", "30", "5", "55", "60", "128", "4", "24", "25", "52", "10", "148", "159", "143", "161"]


# ==================== Telegram Bot API ====================
_BOT_USERNAME_CACHE: Optional[str] = None


def bot(method: str, datas: Optional[Dict[str, Any]] = None, files: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    url = f"https://api.telegram.org/bot{API_KEY}/{method}"
    try:
        if files:
            r = requests.post(url, data=datas or {}, files=files, timeout=20)
        else:
            r = requests.post(url, data=datas or {}, timeout=20)
        return r.json()
    except Exception as e:
        print(f"[BOT ERROR] {method}: {e}")
        return {"ok": False}


def get_bot_username() -> str:
    global _BOT_USERNAME_CACHE
    if _BOT_USERNAME_CACHE:
        return _BOT_USERNAME_CACHE
    res = bot("getme", {})
    username = get_nested(res, "result", "username", default="")
    if username:
        _BOT_USERNAME_CACHE = username
    return username


def keys(val: str, arr: List[Any]) -> str:
    z = "كلمة المرور" if not val else str(val)
    rows: Dict[int, List[Dict[str, str]]] = {0: [{"text": z, "callback_data": "nothing"}]}
    a = 1
    for i, va in enumerate(arr):
        sva = str(va)
        if re.search(r"\d", sva):
            b = f"ok#{val}#{sva}"
        elif sva == "❌":
            b = f"del#{val}"
            rows.setdefault(a, []).append({"text": sva, "callback_data": b})
            continue
        elif sva == "♻️":
            b = "ok#-----"
        elif sva == "✅":
            b = f"true#{val}"
            rows.setdefault(a, []).append({"text": sva, "callback_data": b})
            continue
        else:
            b = f"ok#{val}#{sva}"
        rows.setdefault(a, []).append({"text": sva, "callback_data": b})
        if (i + 1) % 3 == 0:
            a += 1
    ordered = [rows[k] for k in sorted(rows.keys())]
    return json.dumps({"inline_keyboard": ordered}, ensure_ascii=False)


# ==================== سياق التحديث (Update Context) ====================
class BotContext:
    def __init__(self, update: Dict[str, Any]):
        ensure_dirs()
        self.update = update
        self.message = update.get("message")
        self.call = update.get("callback_query")

        self.text: Optional[str] = self.message.get("text") if isinstance(self.message, dict) else None
        self.data: Optional[str] = self.call.get("data") if isinstance(self.call, dict) else None

        msg_chat_id = get_nested(self.message, "chat", "id")
        call_chat_id = get_nested(self.call, "message", "chat", "id")
        self.chat_id = msg_chat_id if msg_chat_id is not None else call_chat_id
        self.chat_id_str = str(self.chat_id) if self.chat_id is not None else ""

        msg_from_id = get_nested(self.message, "from", "id")
        call_from_id = get_nested(self.call, "from", "id")
        self.user_id = msg_from_id if msg_from_id is not None else call_from_id

        msg_mid = get_nested(self.message, "message_id")
        call_mid = get_nested(self.call, "message", "message_id")
        self.message_id = msg_mid if msg_mid is not None else call_mid

        msg_fname = get_nested(self.message, "from", "first_name")
        call_fname = get_nested(self.call, "from", "first_name")
        self.fname = msg_fname if msg_fname is not None else (call_fname or "")

        msg_user = get_nested(self.message, "from", "username")
        call_user = get_nested(self.call, "from", "username")
        self.user = msg_user if msg_user is not None else call_user
        if not self.user:
            self.user = "no user name"

        self.photo = self.message.get("photo") if isinstance(self.message, dict) else None
        self.calid = get_nested(self.call, "id", default="")

        self.bot_username = get_bot_username()
        self.channel = CHANNEL
        self.admin = ADMIN_ID
        self.key = KEY_PAD

        # تحميل البيانات
        self.info = load_json("stor/info.json")
        self.numbers = load_json("stor/numbers.json")
        self.readynumber = load_json("stor/readynum.json")
        self.static = load_json("stor/static.json")
        self.point = load_json("stor/point.json")
        self.check = load_json("stor/check.json")
        self.chart = load_json(f"data/{self.chat_id_str}.json") if self.chat_id_str else {}
        self.refral = load_json("stor/refral.json")
        self.favourite = load_json("stor/favourite.json")

        self.stat = read_text("stat.txt", "ايقاف").strip()
        self.members = [m for m in read_text("mem/members.txt", "").split("\n") if m != ""]

        revral = self.info.get("revral")
        self.set_coin_url = revral if revral is not None else DEF_COIN_URL

        self.el = (self.text or "").split(" ")
        self.ex = (self.data or "").split("#")
        self.tet = (self.text or "").split(" ")

    def send(self, text: str, reply_list: Optional[List[List[Dict[str, Any]]]] = None) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": "markdown",
            "disable_web_page_preview": True,
            "reply_markup": json.dumps({"inline_keyboard": reply_list or []}, ensure_ascii=False),
        }
        return bot("sendmessage", payload).get("result") or {}

    def sendd(self, chat_id: Any, text: str, reply_list: Optional[List[List[Dict[str, Any]]]] = None) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "markdown",
            "reply_markup": json.dumps({"inline_keyboard": reply_list or []}, ensure_ascii=False),
        }
        return bot("sendmessage", payload).get("result") or {}

    def edit(self, text: str, reply_list: Optional[List[List[Dict[str, Any]]]] = None) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "chat_id": self.chat_id,
            "text": text,
            "message_id": self.message_id,
            "parse_mode": "markdown",
            "reply_markup": json.dumps({"inline_keyboard": reply_list or []}, ensure_ascii=False),
        }
        return bot("editmessagetext", payload).get("result") or {}

    def answer(self, text: str) -> None:
        bot("answercallbackquery", {
            "callback_query_id": self.calid,
            "text": text,
            "show_alert": True,
        })

    def save_info(self) -> None:
        save(self.info, "info")

    def save_numbers(self) -> None:
        save(self.numbers, "numbers")

    def save_ready(self) -> None:
        save(self.readynumber, "readynum")

    def save_static(self) -> None:
        save(self.static, "static")

    def save_point(self) -> None:
        save(self.point, "point")

    def save_check(self) -> None:
        save(self.check, "check")

    def save_refral(self) -> None:
        save(self.refral, "refral")

    def save_favourite(self) -> None:
        save(self.favourite, "favourite")

    def save_chart(self) -> None:
        done(self.chart, self.chat_id_str)


# ==================== دوال API الموردين ====================
# 5sim
def get_balance_5sim() -> str:
    api = safe_get(f"http://api1.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}&action=getBalance")
    if api in ("BAD_KEY", "ERROR_SQL"):
        return "false"
    return api


def get_number_5sim(service: str, country: str, operator: str) -> Dict[str, Any]:
    api = safe_get(
        f"http://api1.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}"
        f"&action=getNumber&service={service}&forward=forward&operator={operator}&country={country}"
    )
    if api in ("BAD_ACTION", "BAD_SERVICE", "BAD_KEY", "ERROR_SQL", "NO_NUMBERS", "NO_BALANCE"):
        return {"result": api}
    parts = api.split(":")
    if len(parts) >= 3:
        return {"result": "true", "number": parts[2], "idnumber": parts[1]}
    return {"result": api}


def set_status_5sim(idnum: str, status: Any) -> Dict[str, Any]:
    api = safe_get(
        f"http://api1.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}"
        f"&action=setStatus&status={status}&id={idnum}"
    )
    if api == "ACCESS_ACTIVATOIN":
        return {"resutl": "true", "action": api}
    return {"result": "false", "ation": api}


def get_code_5sim(idnum: str) -> Dict[str, Any]:
    api = safe_get(
        f"http://api1.5sim.net/stubs/handler_api.php?api_key={API_KEY_5SIM}"
        f"&action=getStatus&id={idnum}"
    )
    parts = api.split(":")
    if parts[0] == "STATUS_OK" and len(parts) > 1:
        return {"result": "true", "code": parts[1]}
    return {"result": "false", "action": api}


# vak-sms
def get_balance_vak() -> Any:
    api = safe_get_json(f"https://vak-sms.com/api/getBalance/?apikey={API_KEY_VAK}")
    if isinstance(api, dict) and api.get("error") is None:
        return api.get("balance")
    return api.get("error") if isinstance(api, dict) else None


def get_number_vak(service: str, country: str) -> Dict[str, Any]:
    vak = safe_get_json(f"https://vak-sms.com/api/getNumber/?apikey={API_KEY_VAK}&service={service}&country={country}")
    if isinstance(vak, dict) and vak.get("tel") is not None:
        return {"result": "true", "number": vak.get("tel"), "idnum": vak.get("idNum")}
    return {"result": vak.get("error") if isinstance(vak, dict) else None}


def get_status_vak(status: str, idnum: str) -> Any:
    return safe_get_json(f"https://vak-sms.com/api/setStatus/?apikey={API_KEY_VAK}&status={status}&idNum={idnum}")


def get_sms_vak(idnum: str) -> Dict[str, Any]:
    vak = safe_get_json(f"https://vak-sms.com/api/getSmsCode/?apiKey={API_KEY_VAK}&idNum={idnum}&all")
    if isinstance(vak, dict) and vak.get("error") is not None:
        return {"result": "false"}
    if not isinstance(vak, dict) or vak.get("smsCode") is None:
        return {"result": "NoCode"}
    return {"result": "true", "code": vak}


# sms-activate
def get_balance_sms() -> Dict[str, Any]:
    sms = safe_get(f"https://sms-activate.ru/stubs/handler_api.php?api_key={API_KEY_SMS}&action=getBalance")
    parts = sms.split(":")
    if parts[0] == "ACCESS_BALANCE":
        return {"result": "true", "balance": parts[0]}
    return {"result": sms}


def get_number_sms(service: str, country: str) -> Dict[str, Any]:
    sms = safe_get(
        f"https://sms-activate.ru/stubs/handler_api.php?api_key={API_KEY_SMS}"
        f"&action=getNumber&service={service}&country={country}"
    )
    parts = sms.split(":")
    if parts[0] == "ACCESS_NUMBER" and len(parts) >= 3:
        return {"result": "true", "number": parts[2], "idnum": parts[1]}
    if sms == "NO_BALANCE":
        return {"result": "NO_BALANCE"}
    return {"result": sms}


def get_status_sms(idnum: str, status: Any) -> Dict[str, Any]:
    sms = safe_get(
        f"https://sms-activate.ru/stubs/handler_api.php?api_key={API_KEY_SMS}"
        f"&action=setStatus&id={idnum}&status={status}"
    )
    if sms in ("ACCESS_ACTIVATION", "ACCESS_CANCEL"):
        return {"result": "true"}
    return {"result": sms}


def get_sms_sms(idnum: str) -> Dict[str, Any]:
    sms = safe_get(
        f"https://sms-activate.ru/stubs/handler_api.php?api_key={API_KEY_SMS}"
        f"&action=getStatus&id={idnum}"
    )
    parts = sms.split(":")
    if len(parts) > 1 and parts[1]:
        return {"result": "true", "code": parts[1]}
    if sms == "STATUS-WAIT_CODE":
        return {"result": "nocode"}
    return {"result": sms}


# ==================== الموجه الرئيسي (Dispatcher) ====================
def handle_update(update: Dict[str, Any]) -> None:
    if not update:
        return
    ctx = BotContext(update)
    if ctx.chat_id is None:
        return

    import admin as admin_mod
    import login as login_mod
    import user_section as user_mod
    import wak as wak_mod

    wak_ids = get_nested(ctx.numbers, "wak", "ids", default=[])
    if not isinstance(wak_ids, list):
        wak_ids = []
    wak_ids_str = [str(x) for x in wak_ids]

    if str(ctx.chat_id) == str(ctx.admin):
        admin_mod.handle(ctx)
    elif ctx.chat_id_str in wak_ids_str:
        if user_mod.handle(ctx):
            return
        if login_mod.handle(ctx):
            return
        wak_mod.handle(ctx)
    else:
        if user_mod.handle(ctx):
            return
        login_mod.handle(ctx)
