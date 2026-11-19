"""Alerts that wake a human (fix plan B19): a book that stopped, a feed silent for over 60 seconds, a disk over 80 % full,
or a nightly data run that did not happen.

    python -m india_quant.ops alert-drill        fire every alert once, through every configured channel

Channels (config/ops/alerts.json):
  * log:   <ops>/alerts.jsonl, always;
  * toast: a Windows desktop notification on this computer (no account, nothing leaves the machine), on by default;
  * ntfy:  a push to the ntfy app on a phone (https://ntfy.sh, free, no account), OFF until the user sets
           "ntfy_topic" to a topic of their own choosing. Only the alert's short text is sent, never a price, a
           position or a credential.
An alert fires once when its condition starts, and again only after it has cleared. The supervisor calls check() on
every iteration; nothing here can stop or change a service.
"""

import datetime as _dt
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

GRACE_S = 60
DISK_PCT = 80.0
CONFIG = Path(__file__).resolve().parents[2] / "config" / "ops" / "alerts.json"


def load_config(path=CONFIG):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"toast": True, "ntfy_topic": None}


def conditions(assessment, now, h, disk_path=None, last_nightly=None, nightly_due=None):
    """{key: message} of every condition that holds now (before the grace period)."""
    out = {}
    hours = (assessment or {}).get("phase") in ("market_hours", "closing_auction")
    for c in (assessment or {}).get("checks") or []:
        if not hours or c.get("ok"):
            continue
        if c["name"] in ("main_book", "shadow_book"):
            out["book:%s" % c["name"]] = "INDIA QUANT: the %s stopped or is not evaluating: %s" % (
                c["name"].replace("_", " "), str(c.get("detail"))[:160])
        elif c["name"] == "kotak_feed":
            out["feed"] = "INDIA QUANT: the Kotak feed is silent: %s" % str(c.get("detail"))[:160]
    try:
        u = shutil.disk_usage(str(disk_path or h["ops"]))
        pct = 100.0 * u.used / u.total
        if pct > DISK_PCT:
            out["disk"] = "INDIA QUANT: the disk is %.0f %% full (limit %d %%)" % (pct, DISK_PCT)
    except OSError:
        pass
    if nightly_due is not None and (last_nightly is None or last_nightly < nightly_due):
        out["nightly"] = "INDIA QUANT: the nightly data run for %s has not happened (last: %s)" % (nightly_due, last_nightly)
    return out


def last_nightly_session(data_root):
    """The last session qdata's nightly run published (processed/manifest.json), or None."""
    try:
        m = json.loads((Path(data_root) / "processed" / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    for k in ("complete_through", "last_session", "last_date", "data_to", "to"):
        v = m.get(k)
        if v:
            try:
                return _dt.date.fromisoformat(str(v)[:10])
            except ValueError:
                pass
    return None


# ---------------------------------------------------------------- channels

def toast(title, text):
    """A Windows desktop notification through PowerShell's built-in WinRT toast API (no module to install)."""
    if not sys.platform.startswith("win"):
        return False
    ps = ("[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] "
          "> $null; $t = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent("
          "[Windows.UI.Notifications.ToastTemplateType]::ToastText02); $x = $t.GetElementsByTagName('text'); "
          "$x.Item(0).AppendChild($t.CreateTextNode($env:IQ_TITLE)) > $null; "
          "$x.Item(1).AppendChild($t.CreateTextNode($env:IQ_TEXT)) > $null; "
          "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('INDIA QUANT').Show("
          "[Windows.UI.Notifications.ToastNotification]::new($t))")
    import os
    env = dict(os.environ, IQ_TITLE=title[:60], IQ_TEXT=text[:200])        # passed as data, never spliced into code
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], env=env,
                           capture_output=True, timeout=20)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def ntfy(topic, title, text, opener=None):
    if not topic:
        return False
    req = urllib.request.Request("https://ntfy.sh/%s" % urllib.request.quote(str(topic), safe=""),
                                 data=text[:200].encode("utf-8"), headers={"Title": title[:60], "Priority": "high"})
    try:
        with (opener or urllib.request.urlopen)(req, timeout=10) as r:
            return 200 <= getattr(r, "status", 200) < 300
    except Exception:
        return False


class Alerter:
    def __init__(self, ops_home, cfg=None, clock=None, send_toast=toast, send_ntfy=ntfy):
        self.path = Path(ops_home) / "alerts.jsonl"
        self.cfg = cfg if cfg is not None else load_config()
        self.clock = clock or (lambda: _dt.datetime.now())
        self.toast, self.ntfy = send_toast, send_ntfy
        self.first_seen, self.fired = {}, set()

    def send(self, key, message):
        title = "INDIA QUANT alert: %s" % key
        sent = {"log": True}
        if self.cfg.get("toast", True):
            sent["toast"] = bool(self.toast(title, message))
        if self.cfg.get("ntfy_topic"):
            sent["ntfy"] = bool(self.ntfy(self.cfg["ntfy_topic"], title, message))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"at": self.clock().isoformat(), "key": key, "message": message, "sent": sent}) + "\n")
        return sent

    def check(self, now_conditions):
        """Fire each condition that has held for GRACE_S (disk and nightly at once); re-arm one that cleared.
        -> [keys fired now]."""
        now = self.clock()
        fired = []
        for key, msg in now_conditions.items():
            t0 = self.first_seen.setdefault(key, now)
            wait = 0 if key in ("disk", "nightly") else GRACE_S
            if key not in self.fired and (now - t0).total_seconds() >= wait:
                self.send(key, msg)
                self.fired.add(key)
                fired.append(key)
        for key in list(self.first_seen):
            if key not in now_conditions:
                self.first_seen.pop(key)
                self.fired.discard(key)
        return fired


def drill(ops_home, cfg=None, send_toast=toast, send_ntfy=ntfy):
    """B19's done-criterion: every alert fired once, through every configured channel. -> {key: sent}"""
    a = Alerter(ops_home, cfg, send_toast=send_toast, send_ntfy=send_ntfy)
    msgs = {"book:main_book": "DRILL: the main book stopped", "book:shadow_book": "DRILL: the shadow book stopped",
            "feed": "DRILL: the Kotak feed is silent for over 60 s", "disk": "DRILL: the disk is over 80 % full",
            "nightly": "DRILL: the nightly data run did not happen"}
    return {k: a.send(k, m) for k, m in msgs.items()}
