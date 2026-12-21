"""The local dashboard: http://127.0.0.1:8765

    python -m india_quant.ops dashboard [--port 8765]

Every figure is read, at request time, from what the engine itself persisted: telemetry, ledgers (read only), the news
store, the recorder's status, the nightly reports and the strategy audit. Nothing is cached into a "nice" number and
nothing is invented: a value that does not exist is shown as missing, with the reason.

Controls (POST, each needs the page's token and a localhost Origin, so another site cannot trigger them):
  /api/start    start the session supervisor in its own console window (it opens the Kotak login window; credentials
                are typed there, never in the browser, and never pass through this server)
  /api/kill     the kill switch: a `kill` command into the control inbox of the intraday main book, the intraday
                shadow book and the daily engine. Each applies its own engine.kill(): no new risk, working entries
                cancelled; exits and protective stops keep working. A book that is not running applies it at its start.
  /api/resume   release it (each engine's own resume rules decide; a refusal is reported)
It binds 127.0.0.1 only. It has no order endpoint and no broker credentials.
"""

import datetime as _dt
import json
import os
import secrets
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .. import calendar as cal
from . import REPO, homes
from . import registry as R
from . import supervisor as SV

TOKEN = secrets.token_urlsafe(24)
STARTED = _dt.datetime.now(cal.ist()).isoformat()
PAGE = Path(__file__).with_name("dashboard.html")


def _json(p):
    return SV._json(p)


def _tail_jsonl(path, n=200, match=None, tail_bytes=600000):
    path = Path(path)
    if not path.exists():
        return []
    with open(path, "rb") as fh:
        fh.seek(0, 2)
        size = fh.tell()
        fh.seek(max(0, size - tail_bytes))
        lines = fh.read().decode("utf-8", "replace").splitlines()[1 if size > tail_bytes else 0:]
    out = []
    for ln in lines:
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        if match is None or match(e):
            out.append(e)
    return out[-n:]


def book(home, day):
    """One intraday book, from its telemetry and ledger."""
    t = _json(Path(home) / "telemetry.json")
    if t is None or str(t.get("at", ""))[:10] != str(day):
        return {"ran": False, "home": str(home), "reason": "no telemetry for %s" % day}
    p, st = t.get("paper") or {}, t.get("strategy") or {}
    evs = R._events(Path(home) / "ledger.sqlite", str(day), ("engine_signal", "engine_order_created", "engine_order_state",
                                                             "engine_risk_decision"))
    orders = {}
    for at, k, d in evs:
        if k == "engine_order_created":
            orders[d["order_id"]] = dict(d, at=at, state="CREATED", reasons=[])
        elif k == "engine_order_state" and d.get("order_id") in orders:
            orders[d["order_id"]].update(state=d.get("to"), reasons=d.get("reasons") or ([d["reason"]] if d.get("reason") else []))
    risk = [dict(d, at=at) for at, k, d in evs if k == "engine_risk_decision"]
    ticks = []
    subs = ((t.get("subscriptions") or {}).get("instruments")) or {}
    per = (t.get("ticks") or {}).get("per_instrument") or {}
    for key, v in sorted(subs.items(), key=lambda kv: kv[1].get("symbol") or kv[0]):
        x = per.get(v.get("symbol")) or {}
        ticks.append({"symbol": v.get("symbol"), "class": v.get("class"), "status": v.get("status"), "ltp": x.get("ltp"),
                      "tick_age_seconds": v.get("tick_age_seconds"), "accepted": v.get("accepted"), "rejected": v.get("rejected"),
                      "last_rejection": v.get("last_rejection"), "acknowledged": v.get("acknowledged")})
    return {"ran": True, "home": str(home), "at": t.get("at"), "health": t.get("health"), "label": p.get("label"),
            "feed": {k: v for k, v in (t.get("feed") or {}).items() if k != "decode_problems"},
            "candles": {"built": (t.get("candles") or {}).get("built"), "late": (t.get("candles") or {}).get("late")},
            "ticks": ticks, "strategy": {"evaluations": st.get("evaluations"), "evaluations_by": st.get("evaluations_by"),
                                         "notes": st.get("notes"), "loaded": st.get("loaded"), "signals": st.get("signals")},
            "pnl": p.get("pnl"), "positions": p.get("positions"), "managed_positions": p.get("managed_positions"),
            "open_orders": p.get("open_orders"), "orders_total": p.get("orders_total"), "fills": p.get("fills"),
            "last_fills": p.get("last_fills"), "risk_utilization": p.get("risk_utilization"), "kill_switch": p.get("kill_switch"),
            "reconciliation": p.get("reconciliation"), "unprotected_positions": p.get("unprotected_positions"),
            "orders": sorted(orders.values(), key=lambda o: o["at"], reverse=True)[:300], "risk_decisions": risk[-300:][::-1],
            "news_gate": t.get("news"), "errors": t.get("errors")}


def daily_shadow(h, day):
    led = h["daily"] / "shadow" / "shadow_ledger.sqlite"
    latest = _json(h["daily"] / "shadow" / "reports" / "latest.json") or {}
    evs = R._events(led, None, ("shadow_entry", "shadow_exit"))
    trades = []
    for at, k, d in evs:
        if d.get("date") == str(day):
            trades.append({"at": at, "type": "entry" if k == "shadow_entry" else "exit", "strategy": d.get("strategy"),
                           "instrument": d.get("instrument"), "price": d.get("price"), "qty": d.get("qty"),
                           "stop": d.get("stop"), "target": d.get("target"), "net": d.get("net"), "r_net": d.get("r_net"),
                           "costs": d.get("costs"), "reason": d.get("reason")})
    return {"last_session": latest.get("session"), "open_positions": latest.get("open_shadow_positions"),
            "pending_entries": latest.get("pending_shadow_entries"), "forward_statistics": latest.get("forward_statistics"),
            "freshness": latest.get("freshness"), "trades": trades[-500:]}


def performance(h):
    """Strategy-wise cumulative forward results, each from its own source."""
    rows = []
    fs = (_json(h["daily"] / "shadow" / "reports" / "latest.json") or {}).get("forward_statistics") or {}
    for sid, s in sorted(fs.items()):
        rows.append({"strategy": sid, "venue": "daily_shadow", "closed_trades": s.get("closed_trades"), "open": s.get("open"),
                     "win_rate": s.get("win_rate"), "avg_r_net": s.get("avg_r_net"), "net_inr": s.get("net_inr"),
                     "costs_inr": s.get("costs_inr"), "signals": s.get("signals")})
    fwd = (_json(h["data"] / "live" / "reports" / "latest_status.json") or {})
    rep = None
    wm = (fwd.get("dates") or {}).get("nse_watermark")
    if wm:
        rep = _json(h["data"] / "live" / "reports" / ("%s.json" % wm))
    for key, f in sorted(((rep or {}).get("forward") or {}).items()):
        if f.get("kind") in ("futures", "options"):
            s = f.get("summary") or {}
            rows.append({"strategy": key, "venue": "forward_tracker", "closed_trades": s.get("trades"), "open": None,
                         "win_rate": s.get("win_rate"), "avg_r_net": s.get("avg_r_net"), "net_inr": s.get("net_inr"),
                         "costs_inr": None, "signals": None, "last_session": f.get("last_session")})
    return rows


def download_progress(h):
    reqs = _tail_jsonl(h["history"] / "requests.jsonl", 3)
    d = h["history"] / "5min"
    return {"symbols_stored": len(list(d.glob("*.parquet"))) if d.exists() else 0,
            "last_request": reqs[-1] if reqs else None}


_CACHE = {}
_CACHE_LOCK = __import__("threading").Lock()


def cached_state(day=None, ttl=3.0):
    """state(), computed at most once every `ttl` seconds per date (concurrent requests share one computation)."""
    import time
    with _CACHE_LOCK:
        hit = _CACHE.get(day)
        if hit and time.monotonic() - hit[0] < ttl:
            return hit[1]
        body = json.dumps(state(day), default=str)
        _CACHE[day] = (time.monotonic(), body)
        return body


def _cached(key, fn, ttl=3.0):
    """One computation per key per `ttl` seconds, as JSON text."""
    import time
    with _CACHE_LOCK:
        hit = _CACHE.get(key)
        if hit and time.monotonic() - hit[0] < ttl:
            return hit[1]
        body = json.dumps(fn(), default=str)
        if len(_CACHE) > 300:
            _CACHE.clear()
        _CACHE[key] = (time.monotonic(), body)
        return body


def state(day=None, h=None):
    h = h or homes()
    now = _dt.datetime.now(cal.ist())
    today = now.date()
    day = day or today
    a = SV.assess(now, h)
    a.pop("evaluations", None)
    sup = _json(h["ops"] / "status.json") or {}
    sup_alive = SV._alive((sup.get("supervisor") or {}).get("pid"))
    rec = _json(h["feed"] / str(day) / "status.json")
    nh = SV.news_health(h["news"], now)
    news_events = [e["data"] for e in _tail_jsonl(h["news"] / "events.jsonl", 60, lambda e: e.get("op") in ("event", "update"))]
    audit = R.collect(day, h)
    cat = {e["key"]: e for e in R.catalog()}
    for r in audit["strategies"]:
        e = cat[r["key"]]
        r.update(name=e["name"], universe=e["universe"], cadence=e["cadence"], data_source=e["data_source"],
                 warmup_bars=e["warmup_bars"], gate=e["gate"], entry=e["entry"], exit=e["exit"], stop=e["stop"])
    ops_events = _tail_jsonl(h["ops"] / "events.jsonl", 200)
    daily = _json(h["daily"] / "engine_status.json") or {}
    session = cal.session(day)
    schedule = None
    if session and session.open and session.close:
        auction = cal.cash_auction_start(session)
        schedule = {"open": session.open.isoformat(), "close": session.close.isoformat(),
                    "auction_start": auction.isoformat() if auction else None,
                    "final_close": cal.cash_final_close(session).isoformat()}
    return {
        "now": now.isoformat(), "today": str(today), "day": str(day), "mode": "PAPER ONLY (simulated orders; no broker order endpoint exists)",
        "assessment": a if day == today else None,
        "supervisor": {"running": sup_alive, "status": sup if str(sup.get("session")) == str(day) else None},
        "kotak": {"recorder": rec, "connected": bool(rec and rec.get("connected") and SV._alive(rec.get("pid"))),
                  "note": None if rec else "no recorder status for %s: not logged in / not started" % day},
        "news": {"sources": nh, "latest": news_events[::-1][:60], "decisions": _news_decisions(day, h),
                 "live_note": "live ingestion only (NSE announcements and board meetings, RBI, SEBI); the historical GDELT "
                              "archive is research data and is never shown here"},
        "main_book": book(h["intraday"], day), "shadow_book": book(h["intraday_shadow"], day),
        "daily_engine": {"status": daily, "alive": SV._alive(daily.get("pid")), "shadow": daily_shadow(h, day)},
        "audit": audit, "performance": performance(h), "events": ops_events[::-1],
        "history_download": download_progress(h),
        "session_report": _json(h["ops"] / "reports" / ("session-%s.json" % day)) is not None,
        "session": schedule,
        "server": {"pid": os.getpid(), "started": STARTED},
    }


def _news_decisions(day, h):
    from . import api as A
    return A.news_decisions(day, h)


# ---------------------------------------------------------------- controls

def control(cmd, reason, h=None):
    """kill / resume into each book's control inbox. -> {book: what happened}."""
    from ..engine import service as ES
    h = h or homes()
    if cmd not in ("kill", "resume"):
        return {"error": "unknown command"}
    reason = (reason or "").strip()[:200] or "dashboard %s" % cmd
    out = {}
    for name in ("intraday", "intraday_shadow", "daily"):
        try:
            p = ES.send_control(h[name], cmd, reason="%s (dashboard, %s)" % (reason, _dt.datetime.now(cal.ist()).strftime("%H:%M:%S")))
            out[name] = "queued %s: applied by the running book within seconds, or at its next start" % p.name
        except Exception as e:
            out[name] = "failed: %s: %s" % (type(e).__name__, e)
    with open(h["ops"] / "events.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"at": _dt.datetime.now(cal.ist()).isoformat(), "level": "warning",
                             "what": "dashboard %s switch: %s" % (cmd, reason), "result": out}) + "\n")
    return out


def start_session(h=None, spawn=None, now=None, reason=None):
    """Start the supervisor unless one runs, the day has no session or it is over. Starting is NOT readiness: the reply
    says only that the process was launched; READY comes from the supervisor's measured checks."""
    h = h or homes()
    now = now or _dt.datetime.now(cal.ist())
    sup = _json(h["ops"] / "status.json") or {}
    lock = _json(h["ops"] / "supervisor.lock") or {}
    if SV._alive(lock.get("pid")):
        return {"started": False, "message": "the supervisor is already running (pid %s)" % lock.get("pid")}
    session = cal.session(now.date())
    if session is None:
        return {"started": False, "message": "NSE has no session on %s" % now.date()}
    if session.open is None or session.close is None:
        return {"started": False, "message": "No verified NSE session hours for %s" % now.date()}
    cutoff = cal.recorder_cutoff(now.date())
    if now.time() >= _dt.time.fromisoformat(cutoff):
        return {"started": False, "message": "The session is over. The recorder cutoff was %s IST." % cutoff}
    flags = subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0
    (spawn or subprocess.Popen)([sys.executable, "-m", "india_quant.ops", "session"], cwd=str(REPO), creationflags=flags)
    with open(h["ops"] / "events.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"at": now.isoformat(), "level": "info", "what": "dashboard START SESSION: supervisor launched", "reason": (reason or "direct operator launch")[:200]}) + "\n")
    return {"started": True, "ready": False, "message": "supervisor started in its own window. A second window asks for the Kotak login: "
                                        "type the credentials THERE (never in the browser). This is not readiness: the Engine cell turns READY only "
                                        "when the feed, both books and the news service are measured healthy."}


class Handler(BaseHTTPRequestHandler):
    server_version = "IndiaQuantOps/1"

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        try:
            self.end_headers()
            self.wfile.write(data)
        except (ConnectionError, OSError):            # the browser went away mid-reply: nothing to do
            pass

    def _local(self):
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self._local():
            return self._send(403, '{"error": "local only"}')
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            return self._send(200, PAGE.read_text(encoding="utf-8").replace("__TOKEN__", TOKEN), "text/html")
        if u.path.startswith("/api/"):
            q = parse_qs(u.query)
            try:
                day = _dt.date.fromisoformat(q["date"][0]) if q.get("date") else None
            except ValueError:
                return self._send(400, '{"error": "date must be YYYY-MM-DD"}')
            name = u.path[5:]
            try:
                if name == "state":
                    return self._send(200, cached_state(day))
                from . import api as A
                today = _dt.datetime.now(cal.ist()).date()
                if name == "markets":
                    return self._send(200, _cached(("markets", day), lambda: A.markets(day or today)))
                if name == "candles":
                    sym = (q.get("symbol") or [""])[0][:40]
                    tf = (q.get("tf") or ["5m"])[0]
                    if tf not in ("1m", "5m", "15m") or not sym:
                        return self._send(400, '{"error": "symbol and tf (1m, 5m, 15m) are required"}')
                    return self._send(200, _cached(("candles", day, sym, tf), lambda: A.candles(day or today, sym, tf)))
                if name == "paper":
                    return self._send(200, _cached(("paper", day), lambda: A.paper(day or today)))
                if name == "strategy":
                    key = (q.get("key") or [""])[0][:80]
                    return self._send(200, _cached(("strategy", day, key), lambda: A.strategy(key, day or today), 5.0))
                if name == "history":
                    return self._send(200, _cached(("history",), A.history, 15.0))
                if name == "release":
                    from . import release_view
                    return self._send(200, _cached(("release",), release_view.build, 60.0))
                if name == "research":
                    return self._send(200, _cached(("research",), A.research, 30.0))
                if name == "settings":
                    return self._send(200, _cached(("settings",), A.settings, 30.0))
            except Exception as e:
                return self._send(500, json.dumps({"error": "%s: %s" % (type(e).__name__, e)}))
        return self._send(404, '{"error": "not found"}')

    def do_POST(self):
        origin = self.headers.get("Origin") or ""
        ok_origin = origin == "" or urlparse(origin).hostname in ("127.0.0.1", "localhost")
        try:
            n = min(max(int(self.headers.get("Content-Length") or 0), 0), 65536)
        except ValueError:
            n = 0
        # read the body BEFORE any answer: on Windows, closing a socket with unread data resets the connection, and the
        # client sees "connection aborted" instead of the 403
        raw = self.rfile.read(n) if n else b""
        if not self._local() or not ok_origin or not secrets.compare_digest(self.headers.get("X-Ops-Token") or "", TOKEN):
            return self._send(403, '{"error": "refused"}')
        try:
            body = json.loads(raw.decode("utf-8") or "{}") if raw else {}
        except ValueError:
            body = {}
        u = urlparse(self.path)
        if u.path == "/api/start":
            if not isinstance(body, dict) or body.get("confirm") is not True or not isinstance(body.get("reason"), str) or not body["reason"].strip():
                return self._send(400, json.dumps({"error": "Explicit paper-session confirmation and reason required"}))
            return self._send(200, json.dumps(start_session(reason=body["reason"].strip())))
        if u.path in ("/api/monthly-pause", "/api/monthly-resume"):
            from ..live import target_control
            try:
                record = target_control.set_pause(homes()["data"], u.path.endswith("pause"), body.get("reason"))
                with _CACHE_LOCK:
                    _CACHE.clear()
                return self._send(200, json.dumps(record))
            except (ValueError, OSError) as exc:
                return self._send(400, json.dumps({"error":str(exc)}))
        if u.path in ("/api/kill", "/api/resume"):
            return self._send(200, json.dumps(control(u.path.rsplit("/", 1)[1], body.get("reason"))))
        return self._send(404, '{"error": "not found"}')


def serve(port=8765):
    homes()["ops"].mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("INDIA QUANT dashboard: http://127.0.0.1:%d  (local only; Ctrl+C stops it)" % port)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0
