"""The daily run, after NSE publishes the day's bhavcopies (evenings, IST):

    python -m india_quant.live daily --root ../qdata               # fetch, track forward, paper-trade approved strategies, report
    python -m india_quant.live daily --root ../qdata --no-fetch    # the same on data already ingested
    python -m india_quant.live status --root ../qdata

1. Fetch: the NSE end-of-day pipeline (india_quant.data) from the day after the last processed session to today.
2. Forward tracker: config/live/forward.json's list, on data from protocol periods.forward_paper_from (evidence only).
3. Paper: every PAPER_APPROVED / PAPER_ACTIVE cash strategy through india_quant.live.bridge, each new session in turn.
4. Report: <root>/live/reports/YYYY-MM-DD.md and .json, and <root>/live/reports/latest.md.

Nothing here can place a real order: the paper broker refuses to start unless live trading is disabled.
"""

import argparse
import datetime as _dt
import json
from pathlib import Path

from .. import calendar as cal
from .. import config
from ..research import runner as R
from ..strategy import registry
from . import forward as FW


def _last_session(root):
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    t = pq.read_table(Path(root) / "processed" / "cash_eq_adjusted.parquet", columns=["date"])
    return pc.max(t["date"]).as_py()


def fetch(root):
    from ..data import pipeline as P
    start = _last_session(root) + _dt.timedelta(days=1)
    end = P.today_ist()
    if start > end:
        R.D.fetch_reference(root, end)
        return {"fetched": False, "reason": "already up to date"}
    P.main(["all", "--root", str(root), "--start", start.isoformat(), "--end", end.isoformat()])
    R.D.fetch_reference(root, end)        # the Nifty 50 history and industry list: the calendar and market filter come from it
    return {"fetched": True, "from": str(start), "to": str(end)}


def paper(root, cfg, protocol):
    from ..paper.broker import PaperBroker
    from .bridge import Bridge
    wanted = cfg["paper"]["strategies_from_status"]
    strategies = [registry.REGISTRY[k]() for k in sorted(registry.keys())
                  if registry.REGISTRY[k]().definition.kind in ("per_stock", "cross_sectional")
                  and registry.status(registry.REGISTRY[k]().definition.id) in wanted]
    folder = Path(root) / "live"
    folder.mkdir(parents=True, exist_ok=True)
    b = PaperBroker(str(folder / "paper.sqlite"))
    if b.state.capital is None:
        start = R.D.periods(protocol)["forward"][0]
        b.set_capital(cfg["paper"]["capital"], _dt.datetime(start.year, start.month, start.day, 8, 0, tzinfo=cal.ist()))
    br = Bridge(b, folder / "plans.json", strategies, registry.status)
    done = []
    if strategies:
        ds = R.dataset("per_stock", root, protocol, "forward")
        lo = R.D.periods(protocol)["forward"][0]
        last = _dt.date.fromisoformat(br.plans["last_session"]) if br.plans["last_session"] else None
        for d in ds.calendar:
            if d >= lo and (last is None or d > last):
                br.session(ds, d)
                done.append(str(d))
    st = b.status()
    out = {"strategies": [s.definition.key() for s in strategies], "sessions_replayed": done,
           "status": {k: st.get(k) for k in ("capital", "cash", "equity", "realized", "costs", "kill_reason")},
           "open_positions": {k: v["qty"] for k, v in b.state.positions.items() if v["qty"]},
           "ledger_ok": not b.ledger.verify(), "rejections_today": [e for e in br.plans["log"] if e["date"] in done and e["what"] == "rejected"]}
    b.ledger.close()
    return out


def _md(doc):
    lines = ["# Daily report, %s" % doc["date"], "",
             "Forward data from %s. Evidence only: no status moves. Paper trading uses the paper broker; live trading is disabled." %
             doc["forward_from"], "", "## Forward tracker", "",
             "| strategy | status | closed trades | avg net R | sum R | win rate | integrity | open now | signals for the next session |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for key, v in doc["forward"].items():
        if "skipped" in v:
            lines.append("| %s | %s | %s | | | | | | |" % (key, v["status"], v["skipped"]))
            continue
        sm = v["summary"]
        ok = "clean" if not (v["integrity"]["fills"] or v["integrity"]["costs"]) else json.dumps(v["integrity"])
        sig = ", ".join(x["symbol"] for x in v["next_session_signals"]) or "none"
        op = v.get("open_positions") or []
        now = ", ".join("%s %+.1f%%" % (x["symbol"], 100 * (x["last_close"] / x["entry"] - 1)) for x in op) or "none"
        lines.append("| %s | %s | %d | %s | %s | %s | %s | %s | %s |" % (key, v["status"], sm["trades"], sm.get("avg_r_net", ""), sm.get("sum_r_net", ""),
                                                                       sm.get("win_rate", ""), ok, now, sig))
    p = doc["paper"]
    lines += ["", "## Paper account", "", "Strategies trading: %s" % (", ".join(p["strategies"]) or "none (no strategy is PAPER_APPROVED)"),
              "", "```", json.dumps(p["status"], indent=1, default=str), "```",
              "Open positions: %s. Ledger verified: %s." % (p["open_positions"] or "none", p["ledger_ok"])]
    return "\n".join(lines) + "\n"


def daily(root, do_fetch=True):
    protocol, _ = R.load_protocol()
    cfg = config.load("live/forward.json")
    doc = {"date": None, "fetch": fetch(root) if do_fetch else {"fetched": False, "reason": "--no-fetch"},
           "forward_from": str(R.D.periods(protocol)["forward"][0])}
    doc["date"] = str(_last_session(root))
    doc["forward"] = FW.track(root, cfg["track"], protocol)
    doc["paper"] = paper(root, cfg, protocol)
    folder = Path(root) / "live" / "reports"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / ("%s.json" % doc["date"])).write_text(json.dumps(doc, indent=1, default=str), encoding="utf-8")
    md = _md(doc)
    (folder / ("%s.md" % doc["date"])).write_text(md, encoding="utf-8")
    (folder / "latest.md").write_text(md, encoding="utf-8")
    return doc, md


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.live")
    ap.add_argument("cmd", choices=["daily", "status"])
    ap.add_argument("--root", default="data")
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "daily":
        _, md = daily(a.root, not a.no_fetch)
        print(md)
    else:
        p = Path(a.root) / "live" / "reports" / "latest.md"
        print(p.read_text(encoding="utf-8") if p.exists() else "no report yet: run daily first")
    return 0
