"""The closed-market preflight: everything a Kotak session can prove without a trading market, checked one by one.

python -m india_quant.broker.kotak preflight --symbols RELIANCE,TCS --index "Nifty 50"

It logs in (hidden prompts, in the person's own terminal), downloads and parses the day's scrip master, resolves and
classifies the symbols, opens the market-data socket, authenticates, subscribes, waits for the acknowledgements, then
closes the socket from this side ON PURPOSE and checks that the client reconnects, re-authenticates, re-subscribes
and is acknowledged again. Everything it receives is journaled like a recording (its own journal and meta in the day's
folder), and at the end the journal, the meta, the universe and this report are scanned for the session's secrets.

Twelve checks, each PASS / FAIL / NOT OBSERVED with what was seen. A closed market sends no ordinary ticks, so the
preflight NEVER validates live market data: its report says so, whatever it received.
"""

import asyncio
import datetime as _dt
import json
import time
from pathlib import Path

from ... import calendar as cal
from .. import journal as J
from .feed import KotakFeed

PASS, FAIL, NOT_OBSERVED = "PASS", "FAIL", "NOT OBSERVED"

CHECKS = ("1 login", "2 session parsed", "3 feed URL", "4 scrip master", "5 unique tokens", "6 socket connected",
          "7 socket authenticated", "8 subscriptions accepted", "9 acknowledgements parsed", "10 disconnect and reconnect",
          "11 resubscription", "12 secrets redacted")


class Observer:
    """Every journal entry the feed produced, in order, with the phase it arrived in."""

    def __init__(self, writer):
        self.w = writer
        self.entries = []
        self.phase = "first connection"

    def __call__(self, kind, recv_ns, data):
        self.w.write(kind, recv_ns, data)
        self.entries.append((self.phase, kind, recv_ns, data))

    def of(self, phase=None, kind=None):
        return [(p, k, t, d) for p, k, t, d in self.entries if (phase is None or p == phase) and (kind is None or k == kind)]

    def statuses(self, phase=None):
        return [d.get("state") for _, _, _, d in self.of(phase, J.STATUS)]

    def acked(self, phase):
        keys = set()
        for _, _, _, d in self.of(phase, J.TEXT):
            if d.get("type") == "ack":
                keys |= set(d.get("keys") or []) | set(d.get("symbols") or {})
        return keys

    def sent_keys(self, phase):
        keys = set()
        for _, _, _, d in self.of(phase, J.SENT):
            try:
                m = json.loads(d)
            except ValueError:
                continue
            if str(m.get("event", "")).startswith("subscribe"):
                keys |= {k.strip() for k in str(m.get("inputtoken") or "").split(",") if k.strip()}
        return keys


async def _wait(pred, timeout, step=0.2):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred():
            return True
        await asyncio.sleep(step)
    return pred()


def run(session, refs, indices, home, scrip=None, universe=None, connector=None, ack_timeout=20.0, reconnect_timeout=40.0,
        hold_seconds=20.0, clock_ns=time.time_ns, feed_kwargs=None):
    """-> the preflight report (dict). `scrip`: {"path", "rows", "columns", "problems"} from the scrip master step."""
    # its own folder (<home>/preflight/<date>/): a preflight run is never part of the day's recording, its report or a
    # restart's replay
    home = Path(home) / "preflight"
    w = J.JournalWriter(home, clock_ns=clock_ns)
    keys = sorted({r.key for r in refs} | {i.key for i in indices})
    meta = {"broker": "kotak", "mode": "scrips", "journal": w.path.name, "preflight": True,
            "instruments": [{"key": r.key, "symbol": r.symbol} for r in refs],
            "indices": [{"key": i.key, "symbol": i.symbol} for i in indices], "feed_url": session.feed_url}
    if universe is not None:
        meta["universe"] = {k: {f: e.get(f) for f in ("symbol", "class", "reason", "isin", "orderable", "eligible")}
                            for k, e in universe["instruments"].items()}
    w.path.with_suffix(".meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    obs = Observer(w)
    feed = KotakFeed(session, obs, connector=connector, clock_ns=clock_ns, **dict({"backoff": (1, 2, 5)}, **(feed_kwargs or {})))
    timeline = {}

    async def go():
        stop = asyncio.Event()
        await feed.subscribe(refs, "scrips")
        if indices:
            await feed.subscribe(indices, "index")
        task = asyncio.create_task(feed.run(stop))
        try:
            await _wait(lambda: feed.connected or feed.stopped, 30.0)
            timeline["connected"] = feed.connected
            await _wait(lambda: feed.stopped or keys and set(keys) <= obs.acked("first connection"), ack_timeout)
            if feed.connected and not feed.stopped:
                # the deliberate drop: close the socket from this side, as a network failure would
                obs.phase = "after the forced disconnect"
                timeline["forced_disconnect_at"] = _dt.datetime.fromtimestamp(clock_ns() / 1e9, cal.ist()).isoformat()
                conn = feed.conn
                await conn.close()
                await _wait(lambda: feed.stopped or ("connected" in obs.statuses(obs.phase)
                                                     and set(keys) <= obs.acked(obs.phase)), reconnect_timeout)
                obs.phase = "hold"
                await _wait(lambda: bool(feed.stopped), hold_seconds)
        finally:
            stop.set()
            await asyncio.gather(task, return_exceptions=True)

    try:
        asyncio.run(go())
    finally:
        w.close()
    return evaluate(session, refs, indices, keys, obs, scrip, universe, w.path)


def evaluate(session, refs, indices, keys, obs, scrip, universe, journal_path):
    c = {}
    first, second = "first connection", "after the forced disconnect"
    c["1 login"] = (PASS, "logged in: %r" % session)
    parsed = bool(session.base_url) and bool(session.feed_url) and session.is_valid()
    c["2 session parsed"] = (PASS if parsed else FAIL, "base URL %s, feed URL %s, valid %s" % (
        session.base_url, session.feed_url, session.is_valid()))
    url = session.feed_url or ""
    ok_url = url.startswith("wss://") and len(url) > len("wss://") + 3
    c["3 feed URL"] = (PASS if ok_url and session.feed_url_from_login else (FAIL if not ok_url else NOT_OBSERVED),
                       "%s (%s)" % (url, "from the login response" if session.feed_url_from_login
                                    else "the documented default: the login gave none"))
    if scrip is None:
        c["4 scrip master"] = (NOT_OBSERVED, "no symbol was resolved through the scrip master (--tokens only)")
    else:
        c["4 scrip master"] = (PASS if scrip.get("rows") and not scrip.get("error") else FAIL,
                               "%s: %s rows; columns: %s%s" % (scrip.get("path"), scrip.get("rows"),
                                                               ", ".join(scrip.get("columns") or [])[:400],
                                                               ("; error: %s" % scrip["error"]) if scrip.get("error") else ""))
    if universe is not None:
        dup = [e for e in universe["instruments"].values() if "shared by" in (e.get("reason") or "")
               or "more than one token" in (e.get("reason") or "")]
        unresolved = {s: why for s, why in universe["excluded"].items() if why.startswith("not resolved")}
        c["5 unique tokens"] = (PASS if not dup and not unresolved and refs else FAIL,
                                "%d resolved; unresolved %s; duplicated %s; eligible %s" % (
                                    len(refs), unresolved or "none", [e["symbol"] for e in dup] or "none",
                                    universe["eligible"]))
    else:
        c["5 unique tokens"] = (NOT_OBSERVED, "no universe was built")
    s1 = obs.statuses(first)
    c["6 socket connected"] = (PASS if "connected" in s1 else FAIL, "first connection statuses: %s" % ", ".join(s1[:12]))
    auth = [d for _, k, _, d in obs.of(first, J.TEXT) if d.get("type") in ("auth_ok", "auth_connect", "auth_failed")]
    ok_auth = any(d.get("type") in ("auth_ok", "auth_connect") for d in auth)
    c["7 socket authenticated"] = (PASS if ok_auth and "auth_failed" not in s1 else FAIL,
                                   "auth replies: %s" % json.dumps(auth)[:400])
    sent1 = obs.sent_keys(first)
    refused = [d for _, _, _, d in obs.of(None, J.STATUS) if d.get("state") == "subscribe_refused"]
    c["8 subscriptions accepted"] = (PASS if set(keys) <= sent1 and not refused and ok_auth else FAIL,
                                     "sent %d of %d keys; refused: %s" % (len(set(keys) & sent1), len(keys),
                                                                          [d.get("detail") for d in refused] or "none"))
    a1 = obs.acked(first)
    missing1 = sorted(set(keys) - a1)
    c["9 acknowledgements parsed"] = (PASS if not missing1 else (FAIL if a1 else NOT_OBSERVED),
                                      "acknowledged %d of %d; not acknowledged: %s" % (len(set(keys) & a1), len(keys),
                                                                                      missing1 or "none"))
    s2 = obs.statuses(second)
    reconnected = "disconnected" in s2 and "connected" in s2
    c["10 disconnect and reconnect"] = (PASS if reconnected else (FAIL if s2 else NOT_OBSERVED),
                                        "after the forced close: %s" % ", ".join(s2[:12]) if s2 else "the drop was not attempted")
    sent2, a2 = obs.sent_keys(second), obs.acked(second)
    c["11 resubscription"] = (PASS if reconnected and set(keys) <= sent2 and set(keys) <= a2 else
                              (FAIL if reconnected else NOT_OBSERVED),
                              "re-sent %d of %d, re-acknowledged %d of %d" % (len(set(keys) & sent2), len(keys),
                                                                              len(set(keys) & a2), len(keys)))
    frames = len(obs.of(None, J.BINARY))
    report = {"at": _dt.datetime.now(cal.ist()).isoformat(timespec="seconds"), "journal": journal_path.name,
              "journal_path": str(journal_path),
              "checks": {k: {"result": v[0], "detail": v[1]} for k, v in c.items()},
              "frames_received": frames,
              "market_data": "NOT VALIDATED: a closed-market preflight proves login, subscription and reconnection only; "
                             "%d binary frame(s) were received and are journaled, but live ticks are validated only in a "
                             "trading session (docs/KOTAK_LIVE_SESSION_RUNBOOK.md)" % frames}
    return report


def scan_for_secrets(paths, secrets, texts=()):
    """-> [problems]: any secret (8+ characters; shorter values cannot be told apart from data) found in these files or
    texts. The secrets are compared in memory only and never written."""
    found = []
    long = [(n, str(v).strip()) for n, v in secrets.items() if v and len(str(v).strip()) >= 8]
    short = sorted(n for n, v in secrets.items() if v and len(str(v).strip()) < 8)
    for p in paths:
        try:
            body = Path(p).read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            found.append("%s not readable: %s" % (p, e))
            continue
        for n, v in long:
            if v in body:
                found.append("%s found in %s" % (n, Path(p).name))
    for i, t in enumerate(texts):
        for n, v in long:
            if v in t:
                found.append("%s found in output %d" % (n, i))
    return found, short


def text(report):
    lines = ["Kotak preflight %s (journal %s)" % (report["at"], report["journal"])]
    for k in CHECKS:
        r = report["checks"].get(k)
        if r:
            lines.append("  %-13s %-28s %s" % (r["result"], k, r["detail"]))
    lines.append("  market data: %s" % report["market_data"])
    bad = [k for k in CHECKS if report["checks"].get(k, {}).get("result") != PASS]       # a check not run is not a pass
    lines.append("PREFLIGHT %s" % ("PASSED: all 12 checks" if not bad else "NOT PASSED: %s" % ", ".join(bad)))
    return "\n".join(lines)
