"""Does the terminal show what the records hold?   python -m india_quant.ops verify [--date D]

An independent recount: every figure is taken again straight from the SQLite ledgers and the report files (plain SQL
and JSON here, none of the dashboard's own reading code), then compared with what the dashboard's API returns for the
same date. -> one line per figure: the dashboard's value, the recount, MATCH or MISMATCH. Read only.
"""

import datetime as _dt
import json
import sqlite3
from pathlib import Path

from . import homes


def _rows(path, where="1=1", args=()):
    path = Path(path)
    if not path.exists():
        return []
    con = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=10)
    try:
        return [(a, k, json.loads(p)) for a, k, p in con.execute("select at, kind, payload from events where %s order by seq" % where, args)]
    finally:
        con.close()


def _book(home, day):
    """The recount of one intraday book for `day`."""
    ev = _rows(Path(home) / "ledger.sqlite", "at like ? and kind in ('engine_signal','engine_order_created','engine_order_state',"
                                             "'engine_risk_decision','fill','engine_exit_order','engine_exit_closed')", ("%s%%" % day,))
    fills = [p for _, k, p in ev if k == "fill"]
    net = {}
    cash = 0.0
    for f in fills:
        s = 1 if f["side"] == "BUY" else -1
        net[f["instrument"]] = net.get(f["instrument"], 0) + s * f["qty"]
        cash -= s * f["qty"] * f["price"]
    last = {}
    for _, k, p in ev:
        if k == "engine_order_state":
            last[p["order_id"]] = p["to"]
    return {"signals": sum(1 for _, k, _p in ev if k == "engine_signal"),
            "orders": sum(1 for _, k, _p in ev if k == "engine_order_created"),
            "rejected_orders": sum(1 for v in last.values() if v == "REJECTED"),
            "risk_decisions": sum(1 for _, k, _p in ev if k == "engine_risk_decision"),
            "risk_rejections": sum(1 for _, k, p in ev if k == "engine_risk_decision" and not p.get("approved")),
            "fills": len(fills), "costs": round(sum(f.get("costs") or 0 for f in fills), 2),
            "open_positions": {i: q for i, q in sorted(net.items()) if q},
            "flat_cash_flow": round(cash, 2) if not any(net.values()) else None,
            "exit_orders": sum(1 for _, k, _p in ev if k == "engine_exit_order"),
            "closed": sum(1 for _, k, _p in ev if k == "engine_exit_closed")}


def run(day=None, h=None):
    from .. import calendar as cal
    from ..strategy import registry as SR
    from . import api as A
    from . import dashboard as D
    h = h or homes()
    day = day or _dt.datetime.now(cal.ist()).date()
    state = D.state(day, h)
    paper = A.paper(day, h)
    out = []

    def cmp(name, shown, recount, tol=0.0):
        ok = shown == recount if not tol else (shown is not None and recount is not None and abs(shown - recount) <= tol)
        out.append({"figure": name, "dashboard": shown, "records": recount, "match": bool(ok)})

    # strategy counts
    aud = state["audit"]
    cmp("registered versions (dashboard rows vs strategy registry + 3 runtime candidates)", len(aud["strategies"]), len(SR.keys()) + 3)
    cmp("strategy names", len({r["id"] for r in aud["strategies"] if r["version"] != "runtime"}), len({k.split("@")[0] for k in SR.keys()}))
    cmp("evaluated + not evaluated + retired + research only = registered",
        aud["totals"]["evaluated"] + aud["totals"]["not_evaluated"] + aud["totals"].get("retired", 0)
        + aud["totals"].get("research_only", 0), len(aud["strategies"]))

    # the two intraday books
    for label, key, home in (("main book", "main_book", h["intraday"]), ("shadow book", "shadow_book", h["intraday_shadow"])):
        b, p, rc = state[key], paper["main" if key == "main_book" else "shadow"], _book(home, day)
        if not b["ran"]:
            cmp("%s: ran" % label, False, bool(rc["orders"] or rc["fills"] or rc["signals"]))
            continue
        tel = json.loads((Path(home) / "telemetry.json").read_text(encoding="utf-8"))
        cmp("%s: signals" % label, len(p["signals"]), rc["signals"])
        cmp("%s: orders" % label, len(b["orders"]), rc["orders"])
        cmp("%s: orders (paper page)" % label, len(p["orders"]), rc["orders"])
        # the book's own counter for THIS session (orders_total is lifetime: 20 Nov 2026 it read 26 against 12)
        by_day = (tel.get("paper") or {}).get("orders_by_day")
        if by_day is not None:                 # telemetry written before 21 Nov 2026 has no per-day counter
            cmp("%s: orders (book counter, this session)" % label, by_day.get(str(day), 0), rc["orders"])
        cmp("%s: rejected orders" % label, sum(1 for o in p["orders"] if o["state"] == "REJECTED"), rc["rejected_orders"])
        cmp("%s: fills" % label, b["fills"], rc["fills"])
        cmp("%s: fills (paper page)" % label, len(p["fills"]), rc["fills"])
        cmp("%s: risk decisions" % label, len(b["risk_decisions"]), rc["risk_decisions"])
        cmp("%s: risk rejections" % label, sum(1 for r in b["risk_decisions"] if not r.get("approved")), rc["risk_rejections"])
        cmp("%s: open positions (qty by instrument)" % label, {k: v["qty"] for k, v in sorted((b["positions"] or {}).items())}, rc["open_positions"])
        cmp("%s: costs" % label, (b["pnl"] or {}).get("costs"), rc["costs"], 0.05)
        if rc["flat_cash_flow"] is not None:
            cmp("%s: realized P&L before costs (cash flow of the fills)" % label, (b["pnl"] or {}).get("realized"),
                round(rc["flat_cash_flow"], 2), 0.05)
            cmp("%s: net P&L (equity - capital = cash flow - costs)" % label,
                round(((b["pnl"] or {}).get("equity") or 0) - ((b["pnl"] or {}).get("capital") or 0), 2),
                round(rc["flat_cash_flow"] - rc["costs"], 2), 0.05)
        cmp("%s: P&L equals telemetry" % label, b["pnl"], tel["paper"]["pnl"])
        cmp("%s: exit orders" % label, len(p["exit_orders"]), rc["exit_orders"])
        cmp("%s: closed positions" % label, len(p["closed"]), rc["closed"])
        cmp("%s: kill switch" % label, b["kill_switch"], tel["paper"]["kill_switch"])

    # the daily shadow book
    led = h["daily"] / "shadow" / "shadow_ledger.sqlite"
    ev = _rows(led, "kind in ('shadow_signal','shadow_entry','shadow_exit')")
    sig = sum(1 for _, k, p in ev if k == "shadow_signal" and p.get("session") == str(day))
    ent = sum(1 for _, k, p in ev if k == "shadow_entry" and p.get("date") == str(day))
    exs = [p for _, k, p in ev if k == "shadow_exit" and p.get("date") == str(day)]
    rows = [r for r in aud["strategies"] if r["venue"] == "daily_shadow"]
    cmp("daily shadow: signals", sum(r["signals"] for r in rows), sig)
    cmp("daily shadow: hypothetical entries", sum(r["entries"] for r in rows), ent)
    cmp("daily shadow: hypothetical exits", sum(r["exits"] for r in rows), len(exs))
    cmp("daily shadow: hypothetical net P&L", round(sum(r["net_pnl"] or 0 for r in rows), 2), round(sum(p.get("net") or 0 for p in exs), 2), 0.05)
    cmp("daily shadow: trades listed (paper page)", len(paper["daily_shadow_trades"]), ent + len(exs))
    hist = next((s for s in A.history(h)["sessions"] if s["session"] == str(day)), None)
    if hist and hist.get("daily_shadow"):
        cmp("session history: daily shadow net P&L", hist["daily_shadow"]["net"], round(sum(p.get("net") or 0 for p in exs), 2), 0.05)

    # the forward tracker
    rep = None
    p = h["data"] / "live" / "reports" / ("%s.json" % day)
    if p.exists():
        rep = json.loads(p.read_text(encoding="utf-8"))
    frows = [r for r in aud["strategies"] if r["venue"] == "forward_tracker"]
    want = sum(1 for r in frows if rep and (rep.get("forward") or {}).get(r["key"], {}).get("last_session") == str(day)
               and not (rep["forward"][r["key"]].get("error") or rep["forward"][r["key"]].get("skipped")))
    cmp("futures and options: versions evaluated", sum(1 for r in frows if r["evaluated"]), want)

    # totals
    cmp("total signals = sum of the strategy rows", aud["totals"]["signals"], sum(r["signals"] for r in aud["strategies"]))
    cmp("total net P&L = sum of the strategy rows", aud["totals"]["net_pnl"], round(sum(r["net_pnl"] or 0 for r in aud["strategies"]), 2), 0.05)
    return {"day": str(day), "checks": out, "matched": sum(1 for o in out if o["match"]), "total": len(out),
            "passed": all(o["match"] for o in out)}


def text(r):
    L = ["DASHBOARD vs PERSISTED RECORDS, session %s" % r["day"]]
    for c in r["checks"]:
        L.append("%-8s %-70s dashboard %s | records %s" % ("MATCH" if c["match"] else "MISMATCH", c["figure"],
                                                           json.dumps(c["dashboard"], default=str)[:60], json.dumps(c["records"], default=str)[:60]))
    L.append("%d of %d figures match" % (r["matched"], r["total"]))
    return "\n".join(L)
