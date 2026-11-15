"""Kotak Neo Trade API login (docs/getting-started.md, read 2026-11-14). Market data only: this module logs in and
hands the session to the feed. It knows no order endpoint.

    POST https://mis.kotaksecurities.com/login/1.0/tradeApiLogin     (access token; mobile, UCC, TOTP) -> view token, sid
    POST https://mis.kotaksecurities.com/login/1.0/tradeApiValidate  (+ view token, view sid; MPIN)    -> trade token, sid,
                                                                                                        baseUrl, feedUrl
Secrets (access token, TOTP, MPIN, session token, sid) live in this object's memory for the life of the process. They
are never written, logged or put in an exception message, and repr() hides them. The person running the recorder types
them; nothing in the repository holds them.

Session lifetime is not documented. Kotak's static-IP page says sessions must end before the next trading day, and an
access-token reset ends every session at once; a 401 or a feed auth failure (1120) marks the session invalid here, and
a new login (a fresh TOTP) is the only remedy.
"""

import datetime as _dt
import json
import time
import urllib.error
import urllib.request

from ... import calendar as cal

LOGIN_URL = "https://mis.kotaksecurities.com/login/1.0/tradeApiLogin"
VALIDATE_URL = "https://mis.kotaksecurities.com/login/1.0/tradeApiValidate"
DEFAULT_FEED_URL = "wss://sfeed.kotaksecurities.com/apifeed"     # the SDK guide's default; the login's feedUrl wins
NEO_FIN_KEY = "neotradeapi"


class KotakLoginError(RuntimeError):
    """A refused or failed login. The message never contains a secret."""


def mask(value):
    """"AB123" -> "AB***": enough to tell accounts apart, not enough to be the identifier."""
    if not value:
        return value
    v = str(value)
    return v[:2] + "*" * max(3, len(v) - 2)


def _scrub(text, secrets):
    """A server message with every credential the user typed blanked out (a server that echoes input stays harmless)."""
    for s in sorted((str(x).strip() for x in secrets if x and len(str(x).strip()) >= 4), key=len, reverse=True):
        text = text.replace(s, "***")
    return text


def normalize_mobile(text):
    """The registered mobile as Kotak's login takes it ("+91XXXXXXXXXX", getting-started.md), from what a person types:
    "98765 43210", "9876543210", "919876543210", "+91 98765-43210". -> the normalized number, or None if it is not a
    10-digit Indian mobile number."""
    digits = "".join(c for c in str(text or "") if c.isdigit())
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    return "+91" + digits if len(digits) == 10 and digits[0] in "6789" else None


def _to_wss(url):
    if url.startswith("https://"):
        return "wss://" + url[len("https://"):]
    if url.startswith("http://"):
        return "ws://" + url[len("http://"):]
    if "://" not in url:
        return "wss://" + url.lstrip("/")
    return url


class KotakSession:
    def __init__(self, opener=None, clock=time.time):
        self._open = opener or (lambda req: urllib.request.urlopen(req, timeout=30))
        self._clock = clock
        self._access_token = None
        self._token = None
        self._sid = None
        self.ucc = None
        self.base_url = None
        self.feed_url = None
        self.feed_url_from_login = None
        self.logged_in_at = None
        self.invalid_reason = "not logged in"

    def __repr__(self):
        return "KotakSession(ucc=%s, base_url=%s, feed_url=%s, logged_in_at=%s, valid=%s)" % (
            mask(self.ucc), self.base_url, self.feed_url, self.logged_in_at, self.is_valid())

    # ---------------------------------------------------------------- http

    def _post(self, url, headers, body, step):
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), method="POST",
                                     headers=dict(headers, **{"Content-Type": "application/json", "Accept": "application/json"}))
        try:
            with self._open(req) as resp:
                raw = resp.read()
        except urllib.error.HTTPError as e:
            msg = ""
            try:
                text = e.read().decode("utf-8", "replace")
            except Exception:
                text = ""
            try:
                doc = json.loads(text)
                msg = (doc.get("emsg") or doc.get("message") or doc.get("errMsg") or doc.get("description") or "") \
                    if isinstance(doc, dict) else ""
            except ValueError:
                doc = None
            # Kotak's error bodies are not documented: when no known field names the problem, show the whole body
            # (the caller blanks every value that was typed before anything is printed)
            if not msg and text.strip():
                msg = "(Kotak said: %s)" % " ".join(text.split())[:500]
            raise KotakLoginError("%s refused: HTTP %s %s" % (step, e.code, msg)) from None
        except (urllib.error.URLError, OSError) as e:
            raise KotakLoginError("%s failed: %s" % (step, getattr(e, "reason", e))) from None
        try:
            doc = json.loads(raw.decode("utf-8"))
        except ValueError:
            raise KotakLoginError("%s: the response is not JSON" % step) from None
        data = doc.get("data") if isinstance(doc, dict) else None
        if not isinstance(data, dict) or (data.get("status") not in (None, "success")) or doc.get("stat") == "Not_Ok":
            msg = (doc.get("emsg") or doc.get("message") or (data or {}).get("message") or "") if isinstance(doc, dict) else ""
            raise KotakLoginError("%s refused: %s" % (step, msg or "no data in the response"))
        return data

    # ---------------------------------------------------------------- login

    def login(self, access_token, mobile, ucc, totp, mpin):
        """TOTP login then MPIN validate. -> self. Raises KotakLoginError."""
        for name, v in (("access token", access_token), ("mobile number", mobile), ("UCC", ucc), ("TOTP", totp), ("MPIN", mpin)):
            if not v or not str(v).strip():
                raise KotakLoginError("missing %s" % name)
        typed = [access_token, mobile, ucc, totp, mpin]
        mobile = normalize_mobile(mobile)
        ucc, totp, mpin = ucc.strip().upper(), str(totp).strip().replace(" ", ""), str(mpin).strip()
        typed += [mobile, ucc, totp, mpin]
        # checked here, before anything is sent: a malformed value is a 400 from Kotak with no useful message
        if not mobile:
            raise KotakLoginError("the mobile number must be 10 digits (with or without +91), as registered with Kotak")
        if not ucc.isalnum():
            raise KotakLoginError("the UCC (client code) must be letters and digits only")
        if not (totp.isdigit() and len(totp) == 6):
            raise KotakLoginError("the TOTP must be the 6 digits shown in the authenticator now")
        if not mpin.isdigit():
            raise KotakLoginError("the MPIN must be digits only")
        if any(c.isspace() for c in access_token.strip()) or access_token.strip().lower().startswith("bearer"):
            raise KotakLoginError("the access token must be the token alone (no spaces, no 'Bearer')")
        common = {"Authorization": access_token.strip(), "neo-fin-key": NEO_FIN_KEY}
        view = {}
        try:
            view = self._post(LOGIN_URL, common, {"mobileNumber": mobile, "ucc": ucc, "totp": totp}, "TOTP login")
            if not view.get("token") or not view.get("sid"):
                raise KotakLoginError("TOTP login: no view token or sid in the response")
            trade = self._post(VALIDATE_URL, dict(common, sid=view["sid"], Auth=view["token"]), {"mpin": mpin},
                               "MPIN validate")
        except KotakLoginError as e:
            raise KotakLoginError(_scrub(str(e), typed + [view.get("token"), view.get("sid")])) from None
        if not trade.get("token") or not trade.get("sid"):
            raise KotakLoginError("MPIN validate: no session token or sid in the response")
        self._access_token = access_token.strip()
        self._token, self._sid = trade["token"], trade["sid"]
        self.ucc = ucc
        self.base_url = trade.get("baseUrl")
        self.feed_url = _to_wss(trade["feedUrl"]) if trade.get("feedUrl") else DEFAULT_FEED_URL
        self.feed_url_from_login = bool(trade.get("feedUrl"))        # False: the documented default is being assumed
        self.logged_in_at = _dt.datetime.fromtimestamp(self._clock(), cal.ist())
        self.invalid_reason = None
        return self

    # ---------------------------------------------------------------- state

    def is_valid(self, now=None):
        if self.invalid_reason:
            return False
        now = now or _dt.datetime.fromtimestamp(self._clock(), cal.ist())
        return cal.to_ist(now).date() == self.logged_in_at.date()       # sessions end before the next trading day

    def invalidate(self, reason):
        self.invalid_reason = reason

    def feed_credentials(self):
        """(ucc, sid) for the market-data socket's first message. Only the feed calls this."""
        if not self.is_valid():
            raise KotakLoginError("session not valid: %s" % (self.invalid_reason or "a new trading day needs a new login"))
        return self.ucc, self._sid

    def redact(self, text):
        """`text` with this session's secrets (access token, session token, sid) blanked: for anything the server sends
        that is journaled or printed as received (an unknown message could echo one)."""
        return _scrub(str(text), [self._access_token, self._token, self._sid])

    def access_token(self):
        """The application's access token (the scrip master needs only it)."""
        if not self._access_token:
            raise KotakLoginError("not logged in")
        return self._access_token
