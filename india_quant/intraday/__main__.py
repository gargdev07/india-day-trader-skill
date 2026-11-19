"""python -m india_quant.intraday COMMAND     (the intraday paper runtime; simulated orders only; docs/INTRADAY.md)

  demo [--out DIR]          the offline acceptance demonstration on a synthetic Kotak recording (10 criteria, checked)
  crashtest [--out DIR]     the crash matrix: the process killed at 12 lifecycle points, restarted, invariants checked
  perf [--instruments N] [--minutes M] [--out DIR]
                            a synthetic full session: journal size, report time and memory, runtime throughput
  oracle --date D [--home H]
                            rebuild every stored candle independently from the normalized log and compare
  replay --date D [--feed-home F] [--home H] [--finish]
                            a recorded day (python -m india_quant.broker.kotak record) through the paper runtime;
                            deterministic: run it twice on a fresh --home and the ledgers are the same
  session-report [--date D] [--home H] [--feed-home F]
                            the end-of-day verdict for a live session: COMPLETE only when the feed, exchange-time unit,
                            universe, ledger, live-vs-replay determinism, candles, reconciliation and health all hold
  shadow [--until 15:40] [--home H] [--feed-home F] [--date D]
                            the SHADOW book: the unapproved candidate strategies place SIMULATED orders on the live feed
                            in their own ledger (default ../paper_intraday_shadow), labelled SHADOW_UNAPPROVED; follows
                            the journals `live` writes (run it beside `live`; no second login). Nothing is approved.
  telemetry [--home H]      the runtime's structured state (feed, ticks, candles, strategies, orders, fills, positions,
                            P&L, risk use, reconciliation, errors)
  live [--record-only] [record options of python -m india_quant.broker.kotak]
                            --record-only (the supervisor's default, fix plan B17): record only; the main book runs as
                            `follow`, a journal follower, beside the shadow book.
                            log in (hidden prompts, in this terminal), record Kotak market data AND paper-trade it: every
                            entry is journaled first, then fed to the runtime. A restart replays today's earlier journals
                            first, so nothing is duplicated. Orders are simulated by the paper broker; nothing is sent to
                            Kotak (there is no order code that could).

--home defaults to $INDIA_QUANT_INTRADAY_HOME, else <repository>/../paper_intraday: its own ledger, never the daily
engine's (../paper_engine). --feed-home defaults to the recorder's home (<repository>/../market_feed/kotak).
"""

import argparse
import datetime as _dt
import json
import logging
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def default_home():
    return Path(os.environ.get("INDIA_QUANT_INTRADAY_HOME") or REPO.parent / "paper_intraday")


def S_ids():
    from .strategies import CANDIDATE_RULES
    from .runtime import load_intraday_config
    return [s["id"] for s in load_intraday_config()["strategies"] if s["type"] in CANDIDATE_RULES]


def cal_ist():
    from .. import calendar as cal
    return cal.ist()


def _refuse_daily_home(home):
    daily = (REPO.parent / "paper_engine").resolve()
    h = Path(home).resolve()
    if h == daily or daily in h.parents:
        raise SystemExit("refused: %s is the daily engine's home; the intraday runtime keeps its own ledger" % home)


def _follow(a):
    """The MAIN paper book as a journal follower: started by the supervisor when the live recorder switched its own
    paper runtime off (it keeps recording). Refused while that runtime is still running: one writer per ledger."""
    from .. import calendar as cal
    from ..broker.kotak.__main__ import default_home as feed_default
    from . import shadow_book as SB
    home = Path(a.home) if a.home else default_home()
    _refuse_daily_home(home)
    feed_home = Path(a.feed_home) if a.feed_home else feed_default()
    day = _dt.date.fromisoformat(a.date) if a.date else _dt.datetime.now(cal.ist()).date()
    stopped, why = SB.main_book_followable(feed_home, day)
    if not stopped and not a.finish:
        print("refused: the live recorder still runs its own paper runtime (%s); two writers must never share "
              "%s" % (why, home))
        return 2
    until = None
    if a.until:
        hh, mm = map(int, a.until.split(":"))
        until = _dt.datetime.combine(day, _dt.time(hh, mm), cal.ist())
    gate = None
    if os.environ.get("INDIA_QUANT_NO_NEWS") != "1":
        from ..news.__main__ import default_home as news_home
        from ..news.risk import NewsGate
        from ..news.service import load_config as news_config
        from ..news.store import NewsStore
        gate = NewsGate(NewsStore(news_home()), news_config())
    logging.basicConfig(level=logging.WARNING)
    print("MAIN book follower (%s): catching up from %s for %s, then following%s." % (
        why, feed_home, day, " until %s" % a.until if a.until else ""))
    t = SB.run(home, feed_home, day, until=until, news_gate=gate, main=True)
    if t is None:
        print("no journal for %s in %s" % (day, feed_home))
        return 1
    print("main book follower done: orders %d, fills %d" % (t["paper"]["orders_total"], t["paper"]["fills"]))
    return 0


def _shadow(a):
    from .. import calendar as cal
    from ..broker.kotak.__main__ import default_home as feed_default
    from . import shadow_book as SB
    home = Path(a.home) if a.home else REPO.parent / "paper_intraday_shadow"
    _refuse_daily_home(home)
    if Path(home).resolve() == default_home().resolve():
        raise SystemExit("refused: %s is the main paper book; the shadow book keeps its own ledger" % home)
    feed_home = Path(a.feed_home) if a.feed_home else feed_default()
    day = _dt.date.fromisoformat(a.date) if a.date else _dt.datetime.now(cal.ist()).date()
    until = None
    if a.until:
        hh, mm = map(int, a.until.split(":"))
        until = _dt.datetime.combine(day, _dt.time(hh, mm), cal.ist())
    gate = None
    if os.environ.get("INDIA_QUANT_NO_NEWS") != "1":
        from ..news.__main__ import default_home as news_home
        from ..news.risk import NewsGate
        from ..news.service import load_config as news_config
        from ..news.store import NewsStore
        gate = NewsGate(NewsStore(news_home()), news_config())
    logging.basicConfig(level=logging.WARNING)
    print("SHADOW book: unapproved strategies %s trade SIMULATED orders in %s (status SHADOW_UNAPPROVED; nothing is "
          "approved). Following %s for %s%s." % (", ".join(SB.shadow_strategies()), home, feed_home, day,
                                                 " until %s" % a.until if a.until else ""))
    t = SB.run(home, feed_home, day, until=until, news_gate=gate)
    if t is None:
        print("no journal for %s in %s: start `python -m india_quant.intraday live` first" % (day, feed_home))
        return 1
    p = t["paper"]
    print("shadow book done: orders %s, fills %s, P&L %s; telemetry %s" % (p["orders_total"], p["fills"],
                                                                         json.dumps(p["pnl"]), Path(home) / "telemetry.json"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.intraday")
    ap.add_argument("cmd", choices=["demo", "replay", "telemetry", "live", "crashtest", "perf", "oracle", "session-report",
                                    "research", "shadow", "follow"])
    ap.add_argument("--until")
    ap.add_argument("--instruments", type=int, default=50)
    ap.add_argument("--minutes", type=int, default=10)
    ap.add_argument("--out")
    ap.add_argument("--home")
    ap.add_argument("--feed-home")
    ap.add_argument("--date")
    ap.add_argument("--finish", action="store_true", help="replay: close the session's books at the end of the data")
    a, rest = ap.parse_known_args(argv)
    if a.cmd == "follow":
        return _follow(a)
    if a.cmd == "shadow":
        return _shadow(a)
    home = Path(a.home) if a.home else default_home()
    _refuse_daily_home(home)

    if a.cmd == "demo":
        from . import demo
        rep = demo.demonstrate(a.out)
        print(demo.text(rep))
        return 0 if rep["passed"] else 1

    if a.cmd == "crashtest":
        from . import proof
        rep = proof.crash_matrix(a.out)
        print(proof.crash_text(rep))
        return 0 if rep["passed"] else 1

    if a.cmd == "perf":
        from . import proof
        print(json.dumps(proof.performance(a.out, a.instruments, a.minutes), indent=1, default=str))
        return 0

    if a.cmd == "oracle":
        from . import proof
        if not a.date:
            ap.error("oracle needs --date")
        r = proof.candle_oracle(home, _dt.date.fromisoformat(a.date))
        print(json.dumps({"candles_compared": r["candles_compared"], "differences": r["differences"][:50]}, indent=1, default=str))
        return 0 if not r["differences"] else 1

    if a.cmd == "telemetry":
        p = home / "telemetry.json"
        if not p.exists():
            print("no telemetry in %s yet" % home)
            return 1
        print(p.read_text(encoding="utf-8"))
        return 0

    from ..broker import journal as J
    from ..broker.kotak.__main__ import default_home as feed_default
    from .runtime import InstrumentMaster, IntradayRuntime
    feed_home = Path(a.feed_home) if a.feed_home else feed_default()

    if a.cmd == "research":
        rp = argparse.ArgumentParser(prog="python -m india_quant.intraday research")
        for opt in ("--symbols", "--data-root", "--strategy", "--offline", "--history-home"):
            rp.add_argument(opt)
        rp.add_argument("--source", choices=["yahoo", "kotak"], default="yahoo",
                        help="kotak: Kotak Neo's own 5-minute history (python -m india_quant.broker.kotak history)")
        rp.add_argument("--top", type=int)
        r_args = rp.parse_args(rest)
        for k, v in vars(r_args).items():
            setattr(a, k, v)
        from ..broker import universe as U
        from ..broker.kotak.__main__ import default_data_root, top_symbols
        from . import research as RS
        if a.symbols:
            syms = [s.strip().upper() for s in a.symbols.split(",") if s.strip()]
        else:
            root = Path(a.data_root) if a.data_root else default_data_root()
            if root is None:
                ap.error("research needs --symbols or a readable --data-root")
            syms, last, dropped = top_symbols(root, a.top or 40, U.Reference.from_qdata(root))
            print("universe: the %d classified equities with the largest traded value on %s (%d skipped: %s)" % (
                len(syms), last, len(dropped), ", ".join(dropped) or "none"))
        if a.source == "kotak":
            from ..broker.kotak import history as KH
            data, problems = KH.load_days(Path(a.history_home) if a.history_home else KH.DEFAULT_HOME, syms)
        else:
            data, problems = RS.load_days(syms, offline=a.offline)
        for s, why in problems.items():
            print("no data for %s: %s" % (s, why))
        sessions = len({d for days in data.values() for d in days})
        out = {}
        ids = [a.strategy] if a.strategy else (list(RS.ALL_INTRADAY) if a.source == "kotak" else sorted(S_ids()))
        prev = RS.previous_closes_by_date(list(data), Path(a.data_root) if a.data_root else default_data_root())
        for sid in ids:
            rule, params = RS.strategy_params(sid)
            trades, skipped = RS.backtest_by_symbol(rule, params, data, prev)
            out[sid] = RS.summary(trades, skipped, sessions, len(data))
            print("%s: %s" % (sid, json.dumps(out[sid], default=str)))
        from ..data.atomic import publish_text
        p = home / "research" / ("candidates-%s%s.json" % ("kotak-" if a.source == "kotak" else "", _dt.date.today()))
        publish_text(p, json.dumps(out, indent=1, default=str))
        print("written: %s (research only: nothing is approved)" % p)
        return 0

    if a.cmd == "session-report":
        from ..data.atomic import publish_text
        from . import session_report as SR
        day = _dt.date.fromisoformat(a.date) if a.date else _dt.datetime.now(cal_ist()).date()
        r = SR.session_report(home, feed_home, day)
        out = home / "reports" / ("session-%s.json" % day)
        publish_text(out, json.dumps(r, indent=1, default=str))
        print(SR.text(r))
        print("report: %s" % out)
        return 0 if r["verdict"] == "COMPLETE" else 1

    if a.cmd == "replay":
        if not a.date:
            ap.error("replay needs --date")
        day = _dt.date.fromisoformat(a.date)
        files = J.day_files(feed_home, day)
        if not files:
            print("no recording for %s in %s" % (day, feed_home))
            return 1
        logging.basicConfig(level=logging.WARNING)
        from .runtime import nse_sectors
        rt = IntradayRuntime(home, InstrumentMaster.from_journal_home(feed_home, day, sectors=nse_sectors()))
        first = J.read(files[0])[0]
        from .. import calendar as cal
        rt.start(_dt.datetime.fromtimestamp(first[0]["t"] / 1e9, cal.ist()) if first else _dt.datetime.now(cal.ist()))
        n = rt.replay(files)
        if a.finish:
            rt.finish(rt.now, upto=rt.builder.market_time)
        rt.write_telemetry()
        t = rt.telemetry()
        print("replayed %d entries from %d journal(s): %s" % (n, len(files), json.dumps({
            "ticks": t["ticks"]["validator"], "candles": t["candles"]["built"], "late": t["candles"]["late"],
            "signals": len(t["strategy"]["signals"]), "orders": t["paper"]["orders_total"], "fills": t["paper"]["fills"],
            "pnl": t["paper"]["pnl"], "reconciliation": t["paper"]["reconciliation"]["clean"]}, default=str)))
        print("telemetry: %s" % (home / "telemetry.json"))
        rt.close()
        return 0

    # live: the recorder's login and instrument resolution, with the runtime as its sink
    from .. import calendar as cal
    from ..broker.kotak import __main__ as K
    from ..broker.kotak.recorder import Recorder
    record_only = "--record-only" in rest
    rest = [x for x in rest if x != "--record-only"]
    rec_args = K.record_arguments(rest)
    if rec_args is None:
        return 1
    session, refs, indices, until, today, universe = rec_args
    if record_only:
        # fix plan B17: the recorder only writes journals; every paper book is a journal follower (`follow`, `shadow`),
        # so a book that crashes never touches the recording
        print("recording only (no paper book in this process): the main book is `python -m india_quant.intraday follow`")
        reason = Recorder(feed_home, session, refs, mode="scrips", indices=indices, until=until, universe=universe).run()
        print("stopped: %s" % reason)
        return 0 if not reason.startswith("auth") else 1
    from .runtime import nse_sectors
    master = InstrumentMaster(symbols={r.key: r.symbol for r in refs if r.symbol}, sectors=nse_sectors())
    master.add_meta({"indices": [{"key": i.key, "symbol": i.symbol} for i in indices]})
    master.add_universe(universe["instruments"])
    gate = None
    if os.environ.get("INDIA_QUANT_NO_NEWS") != "1":
        from ..news.__main__ import default_home as news_home
        from ..news.risk import NewsGate
        from ..news.service import load_config as news_config
        from ..news.store import NewsStore
        gate = NewsGate(NewsStore(news_home()), news_config())
        print("news gate: %s (run `python -m india_quant.news run --until 15:40` in another terminal; with it stopped, "
              "the mandatory source goes stale and new entries are refused)" % news_home())
    rt = IntradayRuntime(home, master, source="live", news_gate=gate)
    rt.start(_dt.datetime.now(cal.ist()))
    earlier = J.day_files(feed_home, today)
    if earlier:                                       # a restart: today's journals first (the engine refuses duplicates)
        for p in sorted(earlier[0].parent.glob("frames-*.meta.json")):
            master.add_meta(json.loads(p.read_text(encoding="utf-8")))
        print("restart: replaying %d earlier journal(s) of %s" % (len(earlier), today))
        rt.replay(earlier)
    state = {"file": None, "last_telemetry": None}

    def sink(kind, recv_ns, data, source):
        if state["file"] != source["file"]:
            rt.begin_file(source["file"], today.isoformat())
            state["file"] = source["file"]
        rt.feed(kind, recv_ns, data, source)
        if state["last_telemetry"] is None or recv_ns - state["last_telemetry"] >= 5 * 10 ** 9:
            rt.write_telemetry()
            state["last_telemetry"] = recv_ns
    print("paper runtime: %s (simulated orders only); telemetry in %s" % (home, home / "telemetry.json"))
    recorder = Recorder(feed_home, session, refs, mode="scrips", indices=indices, until=until, sink=sink,
                        universe=universe)
    reason = recorder.run()
    if recorder.sink_failed is None:
        rt.write_telemetry()
    else:                                            # the supervisor's follower owns the main book now: hands off
        print("paper runtime had stopped (%s): its final telemetry is not written" % recorder.sink_failed)
    rt.close()
    print("stopped: %s" % reason)
    return 0 if not reason.startswith("auth") else 1


if __name__ == "__main__":
    sys.exit(main())
