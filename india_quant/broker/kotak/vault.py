"""Unattended Kotak login (the user's decision of 20 Nov 2026, option C): the five login items kept in Windows Credential
Manager, encrypted by Windows for this Windows user, and the TOTP generated here from its secret.

    python -m india_quant.broker.kotak autologin-setup    the user types the items ONCE, hidden, in their own terminal
    python -m india_quant.broker.kotak autologin-test     one real login with them; prints only "ok" or Kotak's refusal
    python -m india_quant.broker.kotak autologin-remove   delete them: every login asks again

What it changes: when the items are stored, the recorder's login (`record`, `intraday live`, the supervisor's session)
uses them instead of asking. Nothing else. There is still no order code anywhere in this repository: the login is used
for market data only, and paper orders are simulated by the paper broker. Real-money trading would need new code AND
the user's explicit permission.

Never: printed, logged, written to a file, put on a command line or in an environment variable, or sent anywhere but
Kotak's own login endpoints (session.py). Stored as one generic credential, target CRED_TARGET, user-scoped.
"""

import base64
import ctypes
import ctypes.wintypes as W
import getpass
import hashlib
import hmac
import json
import struct
import sys
import time

CRED_TARGET = "INDIA_QUANT/kotak_neo_login"
FIELDS = (("access_token", "access token (the Neo app's Trade API page)"),
          ("mobile", "registered mobile (10 digits; +91 optional)"),
          ("ucc", "UCC (client code)"),
          ("mpin", "MPIN"),
          ("totp_secret", "TOTP SECRET KEY (the base32 key shown when you set up the authenticator; not a 6-digit code)"))
CRED_TYPE_GENERIC = 1
CRED_PERSIST_LOCAL_MACHINE = 2
ERROR_ACCESS_DENIED = 5
ERROR_NOT_FOUND = 1168
ERROR_NO_SUCH_LOGON_SESSION = 1312


class VaultError(RuntimeError):
    pass


class CredentialManagerError(VaultError):
    def __init__(self, operation, winerror):
        self.winerror = winerror
        super().__init__(f"Credential Manager refused the {operation} (Windows error {winerror})")


# ---------------------------------------------------------------- TOTP (RFC 6238: HMAC-SHA1, 30 s, 6 digits)

def _key(secret):
    s = str(secret).strip()
    if s.lower().startswith("otpauth://"):          # the QR code's text, pasted whole: take its secret= part
        import urllib.parse
        s = (urllib.parse.parse_qs(urllib.parse.urlparse(s).query).get("secret") or [""])[0]
    s = "".join(s.split()).replace("-", "").upper()
    if s.isdigit():
        raise VaultError("that is a 6-digit CODE, not the secret key: the key is letters A-Z and digits 2-7 "
                         "(16-32 characters), shown when the authenticator is set up")
    s += "=" * (-len(s) % 8)
    try:
        return base64.b32decode(s)
    except Exception:
        raise VaultError("the TOTP secret is not a base32 key") from None


def totp(secret, at=None, step=30, digits=6):
    counter = int((time.time() if at is None else at) // step)
    mac = hmac.new(_key(secret), struct.pack(">Q", counter), hashlib.sha1).digest()
    o = mac[-1] & 0x0F
    code = (struct.unpack(">I", mac[o:o + 4])[0] & 0x7FFFFFFF) % (10 ** digits)
    return str(code).zfill(digits)


def fresh_totp(secret, clock=time.time, sleep=time.sleep, margin=4):
    """A code with at least `margin` seconds of its 30-second window left (waits for the next window otherwise)."""
    left = 30 - (clock() % 30)
    if left < margin:
        sleep(left + 0.5)
    return totp(secret, clock())


# ---------------------------------------------------------------- Windows Credential Manager (advapi32)

class _CRED(ctypes.Structure):
    _fields_ = [("Flags", W.DWORD), ("Type", W.DWORD), ("TargetName", W.LPWSTR), ("Comment", W.LPWSTR),
                ("LastWritten", W.FILETIME), ("CredentialBlobSize", W.DWORD), ("CredentialBlob", ctypes.c_void_p),
                ("Persist", W.DWORD), ("AttributeCount", W.DWORD), ("Attributes", ctypes.c_void_p),
                ("TargetAlias", W.LPWSTR), ("UserName", W.LPWSTR)]


def _api():
    if not sys.platform.startswith("win"):
        raise VaultError("Windows Credential Manager is only on Windows")
    a = ctypes.WinDLL("advapi32", use_last_error=True)
    a.CredWriteW.argtypes = [ctypes.POINTER(_CRED), W.DWORD]
    a.CredReadW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, ctypes.POINTER(ctypes.POINTER(_CRED))]
    a.CredDeleteW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD]
    a.CredFree.argtypes = [ctypes.c_void_p]
    return a


def save(items, target=CRED_TARGET):
    blob = json.dumps({k: items[k] for k, _ in FIELDS}).encode("utf-16-le")
    buf = ctypes.create_string_buffer(blob, len(blob))
    c = _CRED(Type=CRED_TYPE_GENERIC, TargetName=target, Comment="INDIA QUANT: Kotak Neo market-data login",
              CredentialBlobSize=len(blob), CredentialBlob=ctypes.cast(buf, ctypes.c_void_p),
              Persist=CRED_PERSIST_LOCAL_MACHINE, UserName="kotak")
    if not _api().CredWriteW(ctypes.byref(c), 0):
        raise CredentialManagerError("write", ctypes.get_last_error())


def load(target=CRED_TARGET, *, strict=False):
    """Load a login, optionally reporting an unreadable vault separately from a missing item."""
    import os
    if os.environ.get("INDIA_QUANT_NO_VAULT") == "1" and target == CRED_TARGET:
        return None
    try:
        a = _api()
    except VaultError:
        if strict:
            raise
        return None
    p = ctypes.POINTER(_CRED)()
    if not a.CredReadW(target, CRED_TYPE_GENERIC, 0, ctypes.byref(p)):
        if strict:
            error = ctypes.get_last_error()
            if error != ERROR_NOT_FOUND:
                raise CredentialManagerError("read", error)
        return None
    try:
        raw = ctypes.string_at(p.contents.CredentialBlob, p.contents.CredentialBlobSize)
        doc = json.loads(raw.decode("utf-16-le"))
        return doc if all(doc.get(k) for k, _ in FIELDS) else None
    finally:
        a.CredFree(p)


def remove(target=CRED_TARGET):
    if _api().CredDeleteW(target, CRED_TYPE_GENERIC, 0):
        return True
    error = ctypes.get_last_error()
    if error != ERROR_NOT_FOUND:
        raise CredentialManagerError("delete", error)
    return False


def login_items(stored=None, clock=time.time, sleep=time.sleep, *, strict=False):
    """The five values KotakSession.login takes, with a TOTP generated now, or None when nothing is stored."""
    v = stored if stored is not None else load(strict=strict)
    if not v:
        return None
    return {"access_token": v["access_token"], "mobile": v["mobile"], "ucc": v["ucc"], "mpin": v["mpin"],
            "totp": fresh_totp(v["totp_secret"], clock, sleep)}


# ---------------------------------------------------------------- the commands

def setup(ask=None):
    ask = ask or (lambda label: getpass.getpass("%s (hidden): " % label))
    print("Unattended Kotak login: each item is typed hidden and stored ONLY in Windows Credential Manager, encrypted for "
          "this Windows user. Nothing is printed or written anywhere else.")
    items = {k: ask(label).strip() for k, label in FIELDS}
    if not all(items.values()):
        print("refused: every item is needed. NOTHING was stored; run it again.")
        return 1
    try:
        totp(items["totp_secret"])                   # a bad key is refused here, before anything is stored
        save(items)
    except CredentialManagerError as e:
        print(f"refused: {e}. Use a Windows session with access to Credential Manager.")
        return 1
    except VaultError as e:
        print("refused: %s. NOTHING was stored; run it again." % e)
        return 1
    del items
    print("stored. Check it once with: python -m india_quant.broker.kotak autologin-test")
    return 0
