"""The session supervisor: one process that starts, watches and closes every service of an NSE paper session.

    python -m india_quant.ops session [--until 15:40] [--symbols A,B,...] [--top N] [--no-login-window]

Services (each its own process, so one crashing never takes the others down):
  news        python -m india_quant.news run                 restarted automatically if it dies
  live        python -m india_quant.intraday live            the Kotak login (hidden prompts, in ITS OWN console
                                                             window), the recorder, the candle engine and the main
                                                             paper book. It cannot be restarted without a new login:
                                                             if it dies the supervisor says LOGIN REQUIRED and opens
                                                             a new login window. Its restart replays the day's
                                                             journals first; the ledger refuses duplicates.
  shadow      python -m india_quant.intraday shadow          restarted automatically; a restart replays the journals
  daily       python -m india_quant.engine start --forward   started only when NOT running; a running daily engine is
                                                             never stopped, restarted or signalled from here

Readiness is measured, never assumed from a process existing. assess() reads what each service itself persisted
(telemetry, recorder status, news health log, engine heartbeat) and returns one check per dependency with its evidence;
the session is READY only when every critical check passes:
  * the recorder's status is fresh, connected, with every subscription acknowledged
  * in market hours: ticks are fresh for every tradable instrument, and the last 1-minute candle is recent
  * both books' telemetry is fresh, their reconciliation is clean, and every expected strategy is loaded
  * strategy evaluations keep advancing in market hours (a 5-minute strategy that stops being evaluated is "missed")
  * every mandatory news source reported ok recently (the books refuse new entries themselves when it has not)
The books' own gates do the refusing (stale quote, news fail-closed, kill switch, reconciliation): the supervisor never
places, cancels or alters an order, and never touches a protective exit.

Everything it sees and does is appended to <ops home>/events.jsonl; the current picture is <ops home>/status.json.
At the close it runs the intraday session report, the strategy audit and the per-strategy session report.
"""

import datetime as _dt
import json
import logging
import os
import subprocess
import sys
import time
from pathlib import Path

from .. import calendar as cal
from ..data.atomic import publish_text
from ..live import runtime as RT
from . import REPO, homes

log = logging.getLogger("india_quant.ops")
DEFAULT_SYMBOLS = "RELIANCE,HDFCBANK,ICICIBANK,INFY,TCS,SBIN,BHARTIARTL,ITC,LT,AXISBANK"
EXPECTED_SHADOW = None    # None: config/intraday/intraday.json's "shadow" list (fix plan B12)
FRESH = {"telemetry": 45, "recorder": 45, "tick": 90, "candle_1m": 200, "news": 300, "news_slow": 1500, "daily_heartbeat": 1500,
         "evaluation_gap": 420}


def _json(path):
    # retried: the books and the recorder rewrite these files every few seconds, and on Windows a read that meets the
    # rewrite fails (20 Nov 2026: a 10-second "login needed" with the recorder connected)
    from ..data.atomic import read_json
    return read_json(path)


def _age(ts, now):
    if not ts:
        return None
    try:
        t = _dt.datetime.fromisoformat(str(ts))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=cal.ist())
    return (now - t).total_seconds()


def _alive(pid):
    try:
        return pid is not None and RT._process_started(int(pid)) is not None
    except Exception:
        return False


def news_health(news_home, now, tail_bytes=400000):
    """{source: latest health record} from the news store's own log (read only, the tail is enough)."""
    p = Path(news_home) / "events.jsonl"
    if not p.exists():
        return {}
    with open(p, "rb") as fh:
        fh.seek(0, 2)
        size = fh.tell()
        fh.seek(max(0, size - tail_bytes))
        lines = fh.read().decode("utf-8", "replace").splitlines()[1 if size > tail_bytes else 0:]
    out = {}
    for ln in lines:
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        if e.get("op") == "health":
            out[e["data"]["source"]] = e["data"]
    return out


CONTINUOUS_END = _dt.time(15, 15)   # NSE cash: continuous trading ends 15:15; closing auction 15:15-15:35 (3 Aug 2026)


def phase(now, sess):
    if sess is None:
        return "no_session"
    if sess.open is None or sess.close is None:
        return "unverified_session"
    if now < sess.open:
        return "pre_open"
    auction = cal.cash_auction_start(sess)
    if auction and auction <= now < cal.cash_final_close(sess):
        return "closing_auction"
    if now < sess.close:
        return "market_hours"
    return "after_close"


def assess(now, h, prev=None, expected_shadow=EXPECTED_SHADOW, mandatory_news=None):
    """Every dependency, measured from what it persisted. -> {"phase", "checks": [...], "ready", "state", "reasons"}.
    `prev` is the previous assessment (for "are evaluations still advancing"). Pure: it reads files and changes nothing."""
    day = now.date()
    sess = cal.session(day)
    ph = phase(now, sess)
    in_hours = ph in ("market_hours", "closing_auction")
    continuous = ph == "market_hours"                  # stock ticks and candles are expected only then
    checks = []

    def add(name, ok, detail, critical=True, **extra):
        checks.append(dict({"name": name, "ok": bool(ok), "critical": critical, "detail": detail}, **extra))

    add("calendar", sess is not None and sess.open is not None and sess.close is not None,
        "NSE session %s-%s" % (sess.open.strftime("%H:%M"), cal.cash_final_close(sess).strftime("%H:%M"))
        if sess and sess.open and sess.close else "No verified NSE session hours for %s" % day)

    # the recorder (the only process that holds the Kotak session)
    rec = _json(h["feed"] / str(day) / "status.json")
    if rec is None:
        add("kotak_feed", False, "no recorder status for %s: the live recorder has not started (Kotak login needed)" % day)
    else:
        age = _age(rec.get("written"), now)
        alive = _alive(rec.get("pid"))
        ok = alive and age is not None and age <= FRESH["recorder"] and rec.get("connected") and rec.get("state") == "recording"
        why = []
        if not alive:
            why.append("recorder process %s is not running" % rec.get("pid"))
        if age is None or age > FRESH["recorder"]:
            why.append("its status was last written %s s ago" % (round(age) if age is not None else "?"))
        if not rec.get("connected"):
            why.append("the WebSocket is not connected (%s)" % ((rec.get("stats") or {}).get("last_status") or {}).get("state"))
        add("kotak_feed", ok, "; ".join(why) or "connected, %s subscriptions, %s reconnects, %s ticks" % (
            rec.get("subscriptions"), rec.get("reconnects"), (rec.get("stats") or {}).get("ticks")),
            pid=rec.get("pid"), reconnects=rec.get("reconnects"))

    # the two books
    evals = {}
    for name, home, crit in (("main_book", h["intraday"], True), ("shadow_book", h["intraday_shadow"], True)):
        t = _json(home / "telemetry.json")
        if t is None or str(t.get("at", ""))[:10] != str(day):
            add(name, False, "no telemetry for %s in %s: the book is not running" % (day, home), crit)
            continue
        age = _age(t.get("written") or t.get("at"), now)    # the write's wall clock: a quiet feed is not a dead book
        why = []
        if age is None or age > FRESH["telemetry"]:
            why.append("telemetry is %s s old" % (round(age) if age is not None else "?"))
        paper = t.get("paper") or {}
        if not (paper.get("reconciliation") or {}).get("clean", False):
            why.append("reconciliation problems: %s" % (paper.get("reconciliation") or {}).get("problems"))
        if paper.get("kill_switch"):
            why.append("KILL SWITCH engaged: %s" % paper["kill_switch"])
        if t.get("errors"):
            why.append("%d runtime error(s), last: %s" % (len(t["errors"]), str(t["errors"][-1])[:160]))
        st = t.get("strategy") or {}
        if name == "shadow_book":
            from ..intraday.shadow_book import shadow_strategies
            miss = [s for s in (expected_shadow if expected_shadow is not None else shadow_strategies())
                    if s not in (st.get("loaded") or {})]
            if miss:
                why.append("strategies not loaded: %s" % ", ".join(miss))
        evals[name] = st.get("evaluations", 0)
        if continuous:
            subs = ((t.get("subscriptions") or {}).get("instruments")) or {}
            stale = sorted(v.get("symbol") or k for k, v in subs.items()
                           if v.get("class") == "EQUITY" and (v.get("tick_age_seconds") is None or v["tick_age_seconds"] > FRESH["tick"]))
            if stale:
                why.append("no fresh tick (> %d s) for %s" % (FRESH["tick"], ", ".join(stale[:6])))
            last = ((t.get("candles") or {}).get("last") or {}).get("1m") or {}
            ages = [_age(v.get("end"), now) for v in last.values()]
            ages = [a for a in ages if a is not None]
            opened = (now - sess.open).total_seconds()        # the first candles exist only after the open: no
            if opened > FRESH["candle_1m"] and (not ages or min(ages) > FRESH["candle_1m"]):   # "never" alarm at 09:16
                why.append("stale candles: the newest 1-minute candle ended %s s ago" % (round(min(ages)) if ages else "never"))
            p = ((prev or {}).get("evaluations") or {}).get(name)
            if p is not None and p["count"] == evals[name] and (now - p["since"]).total_seconds() > FRESH["evaluation_gap"]:
                why.append("MISSED EVALUATIONS: no strategy evaluation for %d s" % (now - p["since"]).total_seconds())
        gate = (t.get("news") or {}).get("mandatory_source_problems") or []
        add(name, not why, "; ".join(why) or "%d evaluations, %d signals, %d orders, %d fills, reconciliation clean" % (
            st.get("evaluations", 0), len(st.get("signals") or []), paper.get("orders_total", 0), paper.get("fills", 0)),
            crit, entries_refused_by_news=bool(gate), kill_switch=paper.get("kill_switch"),
            health=(t.get("health") or {}).get("status"))
        if gate:
            add(name + "_news_gate", False, "new entries REFUSED (fail-closed): %s" % "; ".join(gate), True)

    # news
    nh = news_health(h["news"], now)
    if mandatory_news is None:
        try:
            from ..news.service import load_config
            mandatory_news = list(load_config().get("mandatory_sources", []))
        except Exception:
            mandatory_news = ["nse_announcements"]
    for src in sorted(set(mandatory_news) | set(nh)):
        rec_h = nh.get(src)
        crit = src in mandatory_news
        if rec_h is None:
            add("news:" + src, False, "no health record: the news service has not polled it", crit)
            continue
        age = _age(rec_h.get("at"), now)
        ok = rec_h.get("state") == "ok" and age is not None and age <= (FRESH["news"] if crit else FRESH["news_slow"])
        add("news:" + src, ok, "state %s, last polled %s s ago, last success %s s before that%s" % (
            rec_h.get("state"), round(age) if age is not None else "?", rec_h.get("last_success_age_s"),
            ("; last error: %s" % str(rec_h.get("error"))[:120]) if rec_h.get("error") else ""), crit)

    # the daily engine (observed only)
    ds = _json(h["daily"] / "engine_status.json")
    if ds is None:
        add("daily_engine", False, "no engine_status.json in %s" % h["daily"], False)
    else:
        age = _age(ds.get("heartbeat_at"), now)
        ok = _alive(ds.get("pid")) and age is not None and age <= FRESH["daily_heartbeat"]
        add("daily_engine", ok, "pid %s %s, heartbeat %s s ago, state %s, kill switch %s" % (
            ds.get("pid"), "alive" if _alive(ds.get("pid")) else "NOT RUNNING", round(age) if age is not None else "?",
            ds.get("state"), ds.get("kill_switch")), False, pid=ds.get("pid"))

    if ph in ("after_close", "no_session"):               # the services stop at the close: not a failure then
        for c in checks:
            if c["critical"] and not c["ok"] and c["name"] != "calendar":
                c["critical"] = False
                c["detail"] += " (outside market hours: expected once the session's services have stopped)"
    crit_fail = [c for c in checks if c["critical"] and not c["ok"]]
    warn = [c for c in checks if not c["critical"] and not c["ok"]]
    if sess is None:
        state = "NO_SESSION"
    elif ph == "after_close":
        state = "AFTER_CLOSE"
    elif not crit_fail:
        state = "READY"
    elif any(c["name"] == "kotak_feed" for c in crit_fail) and rec is None:
        state = "WAITING_FOR_LOGIN"
    else:
        state = "DEGRADED"
    ev = {}
    for name, n in evals.items():
        p = ((prev or {}).get("evaluations") or {}).get(name)
        since = p["since"] if p and p["count"] == n and continuous else now    # only continuous-trading time counts
        ev[name] = {"count": n, "since": max(since, sess.open) if sess else since}
    return {"at": now.isoformat(), "session": str(day), "phase": ph, "state": state, "ready": state == "READY",
            "reasons": ["%s: %s" % (c["name"], c["detail"]) for c in crit_fail],
            "warnings": ["%s: %s" % (c["name"], c["detail"]) for c in warn], "checks": checks, "evaluations": ev}


# ---------------------------------------------------------------- processes

class Supervisor:
    def __init__(self, h=None, until=None, symbols=DEFAULT_SYMBOLS, index="Nifty 50,Nifty Bank", top=None,
                 login_window=True, poll=10.0, clock=None, sleep=time.sleep, spawn=None, max_restarts=5):
        self.h = h or homes()
        self.home = self.h["ops"]
        (self.home / "logs").mkdir(parents=True, exist_ok=True)
        self.symbols, self.index, self.top = symbols, index, top
        self.login_window, self.poll, self.sleep = login_window, poll, sleep
        self.clock = clock or (lambda: _dt.datetime.now(cal.ist()))
        self.until_text = until or cal.recorder_cutoff(self.clock().date())
        self.spawn = spawn or self._spawn
        self.children, self.restarts, self.last_start = {}, {}, {}
        self.max_restarts = max_restarts
        self.lock = RT.RunLock(self.home / "supervisor.lock")
        self.prev = None
        self.last_state = None

    # -- records
    def event(self, level, what, **more):
        doc = dict({"at": self.clock().isoformat(), "level": level, "what": what}, **more)
        with open(self.home / "events.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(doc, default=str) + "\n")
        getattr(log, "warning" if level != "info" else "info")("%s %s", what, more or "")
        return doc

    def write_status(self, a, extra=None):
        doc = dict(a, supervisor={"pid": os.getpid(), "until": self.until_text,
                                  "children": {k: {"pid": getattr(p, "pid", None), "running": self._running(k),
                                                   "restarts": self.restarts.get(k, 0)} for k, p in self.children.items()}},
                   **(extra or {}))
        doc.pop("evaluations", None)
        publish_text(self.home / "status.json", json.dumps(doc, indent=1, default=str))

    # -- processes
    def _spawn(self, name, args, console=False):
        flags = 0
        out = None
        if os.name == "nt":
            flags = subprocess.CREATE_NEW_CONSOLE if console else subprocess.CREATE_NO_WINDOW
        if not console:
            out = open(self.home / "logs" / ("%s-%s.log" % (name, self.clock().strftime("%Y%m%d"))), "ab")
        return subprocess.Popen([sys.executable] + args, cwd=str(REPO), stdout=out, stderr=subprocess.STDOUT if out else None,
                                stdin=None if console else subprocess.DEVNULL, creationflags=flags)

    def _running(self, name):
        p = self.children.get(name)
        return p is not None and p.poll() is None

    def _external(self, name, day):
        """Is the service already running, started by someone else? (its own lock / status file says so)"""
        if name == "live":
            rec = _json(self.h["feed"] / str(day) / "status.json")
            return bool(rec and _alive(rec.get("pid")) and rec.get("state") == "recording")
        if name == "daily":
            ds = _json(self.h["daily"] / "engine_status.json")
            return bool(ds and _alive(ds.get("pid")))
        if name == "shadow":
            t = _json(self.h["intraday_shadow"] / "telemetry.json")
            return bool(t and (_age(t.get("written") or t.get("at"), self.clock()) or 1e9) < FRESH["telemetry"] and not self._running("shadow")
                        and str(t.get("at", ""))[:10] == str(day))
        if name == "news":
            nh = news_health(self.h["news"], self.clock())
            ages = [_age(v.get("at"), self.clock()) for v in nh.values()]
            return bool([a for a in ages if a is not None and a < 150]) and not self._running("news")
        return False

    def _chain_wanted(self, now):
        """Fix plan B14: record the option chains during market hours, but only with the stored unattended login: the
        chain command asks for the access token otherwise, and nobody is at the keyboard. Never critical for READY."""
        session = cal.session(now.date(), "fo")
        cutoff = _dt.time.fromisoformat(cal.recorder_cutoff(now.date(), derivatives_only=True))
        if not session or session.open is None or not (session.open <= now and now.time() < cutoff):
            return False
        if getattr(self, "_chain_login", None) is None:
            try:
                from ..broker.kotak import vault as V
                self._chain_login = bool(V.load())
            except Exception:
                self._chain_login = False
            if not self._chain_login:
                self.event("info", "option chains (B14) not recorded: no stored login (autologin-setup)")
        return self._chain_login

    def commands(self):
        from .qualification import required_symbols as qualification_symbols
        frozen = qualification_symbols(self.clock().date())
        indices = self.index
        if frozen and "Nifty 50" not in indices.split(","):
            indices = ",".join(filter(None, (indices, "Nifty 50")))
        live = ["-m", "india_quant.intraday", "live", "--record-only", "--index", indices, "--until", self.until_text]
        live += ["--top", str(self.top)] if self.top else ["--symbols", self.symbols]
        from ..live.target_daily import required_symbols
        extra, issues = required_symbols(self.h["data"], self.clock().date())
        extra = sorted(set(extra) | set(frozen))
        if issues:
            log.warning("target quote coverage: %s", ", ".join(issues))
        if extra:
            if self.top:
                live += ["--symbols", ",".join(extra)]
            else:
                live[-1] = ",".join(sorted(set(self.symbols.split(",")) | set(extra)))
        return {"news": ["-m", "india_quant.news", "run", "--until", self.until_text],
                "live": live,
                "shadow": ["-m", "india_quant.intraday", "shadow", "--until", self.until_text,
                           "--home", str(self.h["intraday_shadow"]), "--feed-home", str(self.h["feed"])],
                "daily": ["-m", "india_quant.engine", "start", "--forward", "--data-root", str(self.h["data"])],
                "main_follow": ["-m", "india_quant.intraday", "follow", "--until", self.until_text,
                                "--home", str(self.h["intraday"]), "--feed-home", str(self.h["feed"])],
                # fix plan B14: NIFTY and BANKNIFTY option chains every 5 minutes, market data only (no order endpoint)
                "chain": ["-m", "india_quant.broker.kotak", "chain", "--until",
                          cal.recorder_cutoff(getattr(self, "clock", lambda: _dt.datetime.now(cal.ist()))().date(),
                                              derivatives_only=True)]}

    def ensure(self, name, day, now):
        """Start the service if nothing runs it. -> what was done."""
        if self._running(name) or (name not in self.children and self._external(name, day)):
            return "running"                     # ours and alive, or someone else's (a child of ours that died is restarted)
        if name == "daily":
            self.spawn("daily", self.commands()["daily"])            # `engine start` detaches and returns
            self.event("info", "daily engine was not running: started it (engine start --forward)")
            return "started"
        last = self.last_start.get(name)
        if last and (now - last).total_seconds() < 30:
            return "waiting"
        if name in self.children and self.restarts.get(name, 0) >= self.max_restarts:
            return "gave up"
        if name == "live" and not self.login_window:
            return "needs login"
        first = name not in self.children
        self.children[name] = self.spawn(name, self.commands()[name], console=(name == "live"))
        self.last_start[name] = now
        if not first:
            self.restarts[name] = self.restarts.get(name, 0) + 1
            self.event("warning", "%s died: restarted (%d of %d)" % (name, self.restarts[name], self.max_restarts),
                       service=name, note="a login window was opened: type the Kotak credentials there" if name == "live" else None)
        else:
            self.event("info", "started %s" % name, service=name, pid=getattr(self.children[name], "pid", None))
        return "started"

    def _alerts(self, a, now, day):
        """Fix plan B19: wake a human (ops/alerts.py). Never fatal: an alert that cannot be sent is logged."""
        try:
            from . import alerts as AL
            if getattr(self, "alerter", None) is None:
                self.alerter = AL.Alerter(self.h["ops"])
            due = None
            for k in range(1, 15):
                d = day - _dt.timedelta(days=k)
                if cal.session(d) is not None:
                    due = d
                    break
            fired = self.alerter.check(AL.conditions(a, now, self.h, last_nightly=AL.last_nightly_session(self.h["data"]),
                                                     nightly_due=due))
            for k in fired:
                self.event("warning", "ALERT sent: %s" % k)
        except Exception as e:
            self.event("warning", "alert check failed: %s" % e)

    def _freeze(self, when):
        """The code-freeze check (ops/freeze.py), recorded. Never fatal: a session is not stopped for it."""
        try:
            from . import freeze as F
            r = F.check(self.h)
            self.event("info" if r["clean"] else "warning", "code freeze at %s: %s" % (when, F.text(r)))
            return {k: r.get(k) for k in ("frozen", "clean", "digest", "frozen_digest", "changed", "added", "removed")}
        except Exception as e:
            self.event("warning", "code freeze check failed: %s" % e)
            return None

    # -- the session
    def run(self):
        try:
            self.lock.acquire()
        except RT.LockHeld as e:
            print("another supervisor is running: %s" % e)
            return 3
        try:
            return self._run()
        finally:
            self.lock.release()

    def _run(self):
        now = self.clock()
        day = now.date()
        sess = cal.session(day)
        if sess is None or sess.open is None or sess.close is None:
            self.event("info", "no verified NSE session hours for %s: nothing started" % day)
            self.write_status(assess(now, self.h))
            print("No verified NSE session hours for %s. Nothing started." % day)
            return 1
        hh, mm = map(int, self.until_text.split(":"))
        until = _dt.datetime.combine(day, _dt.time(hh, mm), cal.ist())
        if now >= until:
            print("it is already past %s" % self.until_text)
            return 1
        self.event("info", "supervisor started for %s until %s" % (day, self.until_text), pid=os.getpid())
        self.freeze_start = self._freeze("session start")
        print("INDIA QUANT session supervisor: %s until %s. Paper only. Status: %s" % (day, self.until_text, self.home / "status.json"))
        if now > sess.open:
            self.event("warning", "started at %s, after the %s open: strategies that need the 09:15 candle cannot "
                                  "signal today" % (now.strftime("%H:%M"), sess.open.strftime("%H:%M")))
        self.announced = False
        while True:
            now = self.clock()
            if now >= until:
                break
            try:
                self._iteration(day, now)
            except Exception as err:                     # a supervisor that dies silently restarts nothing
                log.exception("supervisor iteration failed")
                try:
                    self.event("warning", "supervisor iteration failed (it continues): %s: %s" % (type(err).__name__, err))
                except Exception:
                    pass
            self.sleep(self.poll)
        return self.close(day)

    def _iteration(self, day, now):
        done = {name: self.ensure(name, day, now) for name in ("daily", "news", "live", "shadow")}
        if self._chain_wanted(now):
            done["chain"] = self.ensure("chain", day, now)
        from ..intraday import shadow_book as SB
        stopped, why = SB.main_book_followable(self.h["feed"], day)
        if stopped is None:
            # the recorder's status could not be read even after retries: change nothing on one bad read (20 Nov 2026:
            # a failed read stopped the follower twice). A follower that is running stays; ensure() restarts a dead one.
            if self._running("main_follow"):
                done["main_follow"] = self.ensure("main_follow", day, now)
        elif stopped:
            # fix plan B17: with a record-only recorder the main book is ALWAYS a follower; a follower that dies is
            # restarted by ensure() and catches up from the journal (the ledger refuses what it already has)
            if not self._running("main_follow") and "records only" not in why:
                self.event("warning", "the main paper book stopped inside the recorder (%s): starting it as a journal "
                                      "follower" % why[:200])
            done["main_follow"] = self.ensure("main_follow", day, now)
        elif self._running("main_follow"):
            # a NEW recorder (the live process was restarted) runs its own main book again: one writer per ledger
            self.children["main_follow"].terminate()
            self.event("warning", "the live recorder restarted with its own main book: stopped the follower (%s)" % why[:200])
            done["main_follow"] = "stopped"
        a = assess(now, self.h, self.prev)
        self.prev = a
        self._alerts(a, now, day)
        if a["state"] != self.last_state:
            self.event("info" if a["ready"] else "warning", "state %s -> %s" % (self.last_state, a["state"]),
                       reasons=a["reasons"][:6])
            print("%s  %s%s" % (now.strftime("%H:%M:%S"), a["state"], (": " + "; ".join(a["reasons"][:3])) if a["reasons"] else ""))
            self.last_state = a["state"]
        if a["ready"] and not self.announced:
            self.announced = True
            self.event("info", "READY: every critical check passes", phase=a["phase"])
        self.write_status(a, {"services": done})

    REPORT_TIMEOUT_S = 1800

    def _session_report(self, day, timeout=None):
        """The intraday session report as a child process, killed after `timeout`. Its output goes to a log file, not
        a pipe: on 20 Nov 2026 subprocess.run(timeout=1800) with captured pipes let it run 82 minutes and held up the
        close. -> its first output line, or why it did not finish."""
        timeout = self.REPORT_TIMEOUT_S if timeout is None else timeout
        log = self.home / "logs" / ("session_report-%s.log" % day.strftime("%Y%m%d"))
        try:
            log.parent.mkdir(parents=True, exist_ok=True)
            with open(log, "w", encoding="utf-8") as fh:
                p = subprocess.Popen([sys.executable, "-m", "india_quant.intraday", "session-report", "--date", str(day),
                                      "--home", str(self.h["intraday"]), "--feed-home", str(self.h["feed"])],
                                     cwd=str(REPO), stdout=fh, stderr=subprocess.STDOUT)
                try:
                    p.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait(timeout=30)
                    self.event("warning", "the session report did not finish in %d s: stopped (rerun it by hand)" % timeout)
                    return "timed out after %d s" % timeout
            return log.read_text(encoding="utf-8").splitlines()[:1]
        except Exception as e:
            return "failed: %s" % e

    def close(self, day):
        """After the stop time: wait for the children, then the reports. -> exit code."""
        self.event("info", "closing the session")
        end = self._freeze("session close")
        start = getattr(self, "freeze_start", None)
        code = {"at_start": start, "at_close": end,
                "changed_during_session": bool(start and end and start.get("digest") != end.get("digest"))}
        if code["changed_during_session"]:
            self.event("warning", "CODE CHANGED DURING THE SESSION: digest %s -> %s" % (start["digest"][:16], end["digest"][:16]))
        try:
            publish_text(self.home / ("code-%s.json" % day), json.dumps(code, indent=1, default=str))
        except Exception:
            pass
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline and any(self._running(n) for n in ("live", "shadow", "news")):
            self.sleep(2)
        still = [n for n in ("live", "shadow", "news") if self._running(n)]
        if still:
            self.event("warning", "still running 120 s after the stop time: %s (left running; they stop on their own)" % ", ".join(still))
        out = {}
        out["intraday_session_report"] = self._session_report(day)
        try:
            from . import report as RP
            path = RP.write(day, self.h)
            out["strategy_session_report"] = str(path)
        except Exception as e:
            out["strategy_session_report"] = "failed: %s: %s" % (type(e).__name__, e)
        a = assess(self.clock(), self.h, self.prev)
        a["state"] = "CLOSED"
        self.write_status(a, {"closing": out})
        self.event("info", "session closed", **out)
        print("session closed: %s" % json.dumps(out, default=str))
        return 0
