# حقوق المطور: الـمـطـور زيڪو الأسـطـورة♕•™
"""Pure Python Session Converter (Telethon <-> Pyrogram StringSession)."""

import base64
import socket
import struct


class TeleSession:
    CURRENT_VERSION = "1"
    _DC_MAP = {
        1: ("149.154.175.53", 443),
        2: ("149.154.167.51", 443),
        3: ("149.154.175.100", 443),
        4: ("149.154.167.91", 443),
        5: ("91.108.56.130", 443),
    }

    def __init__(self, dc_id: int, auth_key: bytes, server_address: str = None, port: int = None, takeout_id: int = None):
        self.dc_id = dc_id
        self.auth_key = auth_key
        self.server_address = server_address
        self.port = port
        self.takeout_id = takeout_id

    @staticmethod
    def encode(data: bytes) -> str:
        return base64.urlsafe_b64encode(data).decode("ascii")

    @staticmethod
    def decode(text: str) -> bytes:
        pad = len(text) % 4
        if pad:
            text += "=" * (4 - pad)
        return base64.urlsafe_b64decode(text.encode("ascii"))

    @classmethod
    def from_string(cls, session_string: str) -> "TeleSession":
        body = session_string[1:]
        raw = cls.decode(body)
        ip_len = 4 if len(body) == 352 else 16
        dc_id = raw[0]
        ip_bytes = raw[1 : 1 + ip_len]
        port = struct.unpack(">H", raw[1 + ip_len : 3 + ip_len])[0]
        auth_key = raw[3 + ip_len : 3 + ip_len + 256]
        try:
            family = socket.AF_INET if ip_len == 4 else socket.AF_INET6
            server_address = socket.inet_ntop(family, ip_bytes)
        except Exception:
            server_address = "149.154.167.51"
        return cls(dc_id, auth_key, server_address, port)

    def to_string(self) -> str:
        if self.server_address is None or self.port is None:
            self.server_address, self.port = self._DC_MAP.get(self.dc_id, ("149.154.167.51", 443))
        try:
            family = socket.AF_INET6 if ":" in self.server_address else socket.AF_INET
            ip_packed = socket.inet_pton(family, self.server_address)
        except Exception:
            ip_packed = socket.inet_pton(socket.AF_INET, "149.154.167.51")
        packed = bytes([self.dc_id]) + ip_packed + struct.pack(">H", self.port) + self.auth_key[:256]
        return self.CURRENT_VERSION + self.encode(packed)


class PyroSession:
    STRING_SIZE = 351
    STRING_SIZE_64 = 356

    def __init__(self, dc_id: int, auth_key: bytes, user_id: int = None, is_bot: bool = False, test_mode: bool = False, api_id: int = None):
        self.dc_id = dc_id
        self.auth_key = auth_key
        self.user_id = user_id
        self.is_bot = is_bot
        self.test_mode = test_mode
        self.api_id = api_id

    @classmethod
    def from_string(cls, session_string: str) -> "PyroSession":
        raw = TeleSession.decode(session_string)
        length = len(session_string)
        if length == cls.STRING_SIZE:
            dc_id = raw[0]
            test_mode = bool(raw[1])
            auth_key = raw[2:258]
            user_id = struct.unpack(">I", raw[258:262])[0]
            is_bot = bool(raw[262])
            api_id = None
        elif length == cls.STRING_SIZE_64:
            dc_id = raw[0]
            test_mode = bool(raw[1])
            auth_key = raw[2:258]
            user_id = struct.unpack(">Q", raw[258:266])[0]
            is_bot = bool(raw[266])
            api_id = None
        else:
            dc_id = raw[0]
            api_id = struct.unpack(">I", raw[1:5])[0]
            test_mode = bool(raw[5])
            auth_key = raw[6:262]
            user_id = struct.unpack(">Q", raw[262:270])[0]
            is_bot = bool(raw[270])
        return cls(dc_id, auth_key, user_id, is_bot, test_mode, api_id)

    def to_string(self) -> str:
        packed = (
            bytes([self.dc_id])
            + struct.pack(">I", self.api_id or 0)
            + bytes([1 if self.test_mode else 0])
            + self.auth_key[:256]
            + struct.pack(">Q", self.user_id or 9999)
            + bytes([1 if self.is_bot else 0])
        )
        return TeleSession.encode(packed).rstrip("=")


class MangSession:
    @staticmethod
    def TELETHON_TO_PYROGRAM(telethon_string: str) -> str:
        tele = TeleSession.from_string(telethon_string)
        pyro = PyroSession(tele.dc_id, tele.auth_key)
        return pyro.to_string()

    @staticmethod
    def PYROGRAM_TO_TELETHON(pyrogram_string: str) -> str:
        pyro = PyroSession.from_string(pyrogram_string)
        tele = TeleSession(pyro.dc_id, pyro.auth_key)
        return tele.to_string()
