"""The end-of-day verdict for a live paper session: COMPLETE only when every integrity condition holds, otherwise
INCOMPLETE with every reason.

python -m india_quant.intraday session-report --date 2026-11-16

Read only on the live homes: the recorder's day folder and the paper runtime's home are read, never written (the
runtime's ledger is opened to read and verify its hash chain). Checks:

  feed            the recorder's report (broker.kotak.report): the whole session recorded, every subscription
                  acknowledged, every instrument ticking, no unexplained outage, no damaged journal
  exchange time   the unit the report measures from the data must be the unit config/intraday/intraday.json assumes
  universe        every journal carries a classified universe, and at least one instrument was eligible
  ledger          the live paper ledger's hash chain verifies
  determinism     a fresh replay of the same journals (in a temporary home) gives the same signals, orders, risk
                  decisions, fills and exits as the live run
  candles         an independent rebuild of every stored candle from the normalized log matches (proof.candle_oracle)
  reconciliation  cash, positions and fills reconcile at the end of the replay; no MIS position is still open
  health          the replay's final telemetry health is ok (no unprotected or blind position, no feed problem)

The paper results are SIMULATED fills on real market data; nothing here is an exchange fill.
"""

import datetime as _dt
import json
import logging
import shutil
import tempfile
from pathlib import Path

from .. import calendar as cal
from ..broker import journal as J
from ..broker.kotak import report as R
from ..paper.ledger import Ledger
from . import proof
from .runtime import InstrumentMaster, IntradayRuntime, load_intraday_config

# everything the trading decided and did is compared; left out are the process's own bookkeeping, which carries the
# wall clock or the process (start, recovery, capital opening) or repeats per market event (stage markers)
NOT_COMPARED = ("engine_started", "engine_recovery", "engine_stopped", "capital_set", "engine_market_event",
                "engine_market_event_done", "engine_event_stage", "engine_strategy_activation")


def _trading_events(ledger, day=None):
    """The ledger's trading events, of `day` only when given: a book's ledger keeps every session it ran (20 Nov 2026:
    the check compared 16 and 20 Nov, 1,064 events, with one day's replay, 163)."""
    return [(e["kind"], e["at"], {k: v for k, v in e["payload"].items() if k != "pid"})
            for e in ledger.events() if e["kind"] not in NOT_COMPARED and (day is None or str(e["at"])[:10] == str(day))]


def session_report(home, feed_home, day, now=None):
    home, feed_home = Path(home), Path(feed_home)
    checks = {}
    files = J.day_files(feed_home, day)
    if not files:
        return {"date": str(day), "verdict": "INCOMPLETE", "reasons": ["no recording for %s in %s" % (day, feed_home)],
                "checks": {}}

    # feed
    rep = R.report(feed_home, day, now=now)
    cov = rep["coverage"]
    checks["feed"] = (cov["complete"], "; ".join(cov["why_not_complete"]) or "the whole session recorded (%d instruments)" %
                      cov["subscribed"])

    # exchange time
    icfg = load_intraday_config()
    assumed = icfg["exchange_time"]["unit"]
    verdicts = {k: v.get("verdict") for k, v in rep["calibration"].items()}
    measured = verdicts.get("last_trade_time")
    checks["exchange time"] = (measured == assumed, "configured %s; measured: %s" % (
        assumed, ", ".join("%s %s" % kv for kv in verdicts.items())))

    # universe
    metas = sorted((feed_home / day.isoformat()).glob("frames-*.meta.json"))
    master = InstrumentMaster.from_journal_home(feed_home, day)
    without = [m.name for m in metas if "universe" not in json.loads(m.read_text(encoding="utf-8"))]
    eligible = sorted(s for s, c in master.classes.items() if c == "EQUITY")
    checks["universe"] = (not without and bool(eligible), "eligible %s; not tradable %s%s" % (
        eligible, sorted(s for s, c in master.classes.items() if c != "EQUITY"),
        "; journals without a classified universe: %s" % without if without else ""))

    # ledger
    lp = home / "ledger.sqlite"
    live_events = None
    if not lp.exists():
        checks["ledger"] = (False, "no paper ledger in %s" % home)
    else:
        try:
            led = Ledger(lp)
            problems = led.verify()
            live_events = _trading_events(led, day)
            led.db.close()
            checks["ledger"] = (not problems, "hash chain intact (%d trading events)" % len(live_events) if not problems
                                else "; ".join(problems[:3]))
        except Exception as e:
            checks["ledger"] = (False, "%s: %s" % (type(e).__name__, e))

    # determinism, reconciliation and health: a fresh replay
    tmp = Path(tempfile.mkdtemp(prefix="iq-session-replay-"))
    try:
        level = logging.root.manager.disable
        logging.disable(logging.WARNING)
        try:
            from .runtime import nse_sectors
            from ..paper.ledger import scratch
            with scratch():                              # the replay's ledger lives in tmp and is deleted below
                rt = IntradayRuntime(tmp, InstrumentMaster.from_journal_home(feed_home, day, sectors=nse_sectors()))
            first = J.read(files[0])[0]
            rt.start(_dt.datetime.fromtimestamp(first[0]["t"] / 1e9, cal.ist()) if first else _dt.datetime.now(cal.ist()))
            rt.replay(files)
            rt.finish(rt.now, upto=rt.builder.market_time)
            replay_events = _trading_events(rt.engine.broker.ledger, day)
            t = rt.telemetry()
            data_end = rt.builder.market_time
        finally:
            logging.disable(level)
        if live_events is None:
            checks["determinism"] = (False, "no live ledger to compare")
        else:
            same = live_events == replay_events
            first_diff = next((i for i, (a, b) in enumerate(zip(live_events, replay_events)) if a != b), None)
            checks["determinism"] = (same, "live and replay agree on %d trading events" % len(live_events) if same else
                                     "live %d vs replay %d trading events; first difference at %s" % (
                                         len(live_events), len(replay_events), first_diff))
        rec = t["paper"]["reconciliation"]
        mis_open = [p for p, v in (t["paper"]["positions"] or {}).items()]
        checks["reconciliation"] = (rec["clean"] and not mis_open,
                                    "clean" if rec["clean"] and not mis_open else
                                    "problems %s; open at the end: %s" % (rec["problems"], mis_open or "none"))
        checks["health"] = (t["health"]["status"] == "ok", "; ".join(t["health"]["reasons"]) or "ok")
        summary = {"signals": len(t["strategy"]["signals"]), "orders": t["paper"]["orders_total"],
                   "rejected_orders": t["paper"]["rejected_orders"], "activation_rejections": t["paper"]["activation_rejections"],
                   "fills": t["paper"]["fills"], "pnl": t["paper"]["pnl"], "candles": t["candles"]["built"],
                   "ticks": t["ticks"]["validator"], "late_ticks": t["candles"]["late"],
                   "outages": t["feed"]["outages"], "subscriptions": {k: v["status"] for k, v in
                                                                      t["subscriptions"]["instruments"].items()}}
        rt.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # candles
    sess = cal.session(day)
    early = data_end is not None and sess is not None and sess.close is not None and data_end < sess.close
    orc = proof.candle_oracle(home, day, upto=data_end if early else None)
    checks["candles"] = (orc["candles_compared"] > 0 and not orc["differences"],
                         "%d candles rebuilt independently, %d differences" % (orc["candles_compared"], len(orc["differences"])))

    reasons = ["%s: %s" % (k, why) for k, (ok, why) in checks.items() if not ok]
    return {"date": str(day), "verdict": "COMPLETE" if not reasons else "INCOMPLETE", "reasons": reasons,
            "checks": {k: {"ok": ok, "detail": why} for k, (ok, why) in checks.items()},
            "summary": summary, "fills_are": "SIMULATED by the paper broker on real market data, not exchange fills"}


def text(r):
    lines = ["session %s: %s" % (r["date"], r["verdict"])]
    for k, c in r["checks"].items():
        lines.append("  %-4s %-15s %s" % ("ok" if c["ok"] else "FAIL", k, c["detail"]))
    if r.get("summary"):
        s = r["summary"]
        lines.append("  paper: %d signals, %d orders (%d rejected, %d by the activation gate), %d fills (simulated); P&L %s" % (
            s["signals"], s["orders"], s["rejected_orders"], s["activation_rejections"], s["fills"], json.dumps(s["pnl"])))
    return "\n".join(lines)
