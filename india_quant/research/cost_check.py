"""An independent check of the costs the engines charge (PREREGISTRATION_5_costs.md).

`reference_order` recomputes Zerodha's charges with its rates written out here, not read from config/costs, so a wrong or
missing rule in the schedule, or a slip in india_quant.costs, shows up as a difference. `reconcile` re-prices every trade a
cash or futures run produced: the segment it should be charged as, every order it needed (rolls included), and that the
costs were subtracted. Both come from the same published rates as the schedule, so they catch coding and table mistakes,
not a wrong rate copied from the source.
"""

import datetime as _dt

_d = _dt.date.fromisoformat
START = _d("2020-07-01")
COMPONENTS = ("brokerage", "stt", "exchange", "sebi", "stamp", "dp", "gst")

# (from, percent of value), in date order; a rate holds until the next one starts
STT = {"cash_intraday": ("sell", [("2020-07-01", 0.025)]),
       "cash_delivery": ("both", [("2020-07-01", 0.1)]),
       "futures": ("sell", [("2020-07-01", 0.01), ("2023-04-01", 0.0125), ("2024-10-01", 0.02), ("2026-04-01", 0.05)]),
       "options": ("sell", [("2020-07-01", 0.05), ("2023-04-01", 0.0625), ("2024-10-01", 0.1), ("2026-04-01", 0.15)])}
EXCHANGE = {"cash": [("2020-07-01", 0.0034501), ("2023-04-01", 0.00335), ("2024-04-01", 0.00332), ("2024-10-01", 0.00307)],
            "futures": [("2020-07-01", 0.0020001), ("2023-04-01", 0.002), ("2024-04-01", 0.00198), ("2024-10-01", 0.00183)],
            "options": [("2020-07-01", 0.0530001), ("2023-04-01", 0.0505), ("2024-04-01", 0.05), ("2024-10-01", 0.03553)]}
SEBI_PCT = 0.0001                     # Rs 10 a crore
STAMP_BUY_PCT = {"cash_delivery": 0.015, "cash_intraday": 0.003, "options": 0.003, "futures": 0.002}
DP_PER_SELL = 15.34                   # delivery sells, GST included
GST_PCT = 18.0                        # on brokerage, exchange and SEBI charges


class ReferenceError_(ValueError):
    pass


def _rate(table, d):
    r = None
    for start, pct in table:
        if _d(start) <= d:
            r = pct
    return r


def reference_order(segment, d, side, value):
    """-> {component: rupees} for one executed order of `value` rupees (premium value for options)."""
    if d < START:
        raise ReferenceError_("no reference rates before %s" % START)
    if segment not in STT or side not in ("buy", "sell"):
        raise ReferenceError_("unknown segment or side: %s %s" % (segment, side))
    c = dict.fromkeys(COMPONENTS, 0.0)
    if segment in ("cash_intraday", "futures"):
        c["brokerage"] = min(20.0, value * 0.03 / 100)
    elif segment == "options":
        c["brokerage"] = 20.0 if value > 0 else 0.0
    stt_side, table = STT[segment]
    if stt_side in ("both", side):
        c["stt"] = value * _rate(table, d) / 100
    c["exchange"] = value * _rate(EXCHANGE["cash" if segment.startswith("cash") else segment], d) / 100
    c["sebi"] = value * SEBI_PCT / 100
    if side == "buy":
        c["stamp"] = value * STAMP_BUY_PCT[segment] / 100
    if segment == "cash_delivery" and side == "sell" and value > 0:
        c["dp"] = DP_PER_SELL
    c["gst"] = (c["brokerage"] + c["exchange"] + c["sebi"]) * GST_PCT / 100
    return c


def reference_total(segment, d, side, value):
    return sum(reference_order(segment, d, side, value).values())


TOL_INR = 0.011                       # the engines round costs to the paisa
TOL_R = 0.00011                       # and net R to four places
MAX_SHOWN = 20


def _cash_expected(t):
    if t.get("exit_fills"):                   # engine 5 split exit: delivery, one sell order per fill
        cost = reference_total("cash_delivery", t["entry_date"], "buy", t["entry"] * t["shares"])
        for f in t["exit_fills"]:
            cost += reference_total("cash_delivery", f["date"], "sell", f["price"] * f["qty"])
        return "cash_delivery", cost
    segment = "cash_intraday" if t["entry_date"] == t["exit_date"] else "cash_delivery"
    cost = (reference_total(segment, t["entry_date"], "buy", t["entry"] * t["shares"]) +
            reference_total(segment, t["exit_date"], "sell", t["exit"] * t["shares"]))
    return segment, cost


def _futures_expected(t, bars):
    s = 1 if t["direction"] == "long" else -1
    lot = t["shares"]
    e_bar, x_bar = bars[t["entry_index"]], bars[t["exit_index"]]
    e_real = t["entry"] - (e_bar["c"] - e_bar["raw_c"])
    x_real = t["exit"] - (x_bar["c"] - x_bar["raw_c"])
    side_in, side_out = ("buy", "sell") if s > 0 else ("sell", "buy")
    cost = reference_total("futures", t["entry_date"], side_in, e_real * lot) + reference_total("futures", t["exit_date"], side_out, x_real * lot)
    for k in t["roll_indices"]:
        b = bars[k]
        cost += reference_total("futures", b["d"], side_out, b["raw_c"] * lot) + reference_total("futures", b["d"], side_in, b["next_raw_c"] * lot)
    return "futures", cost


def applies(kind):
    return kind in ("per_stock", "cross_sectional", "futures")


def reconcile(trades, ds, kind):
    """-> {clean, checked, problems_total, by_problem, shown}. Options are not covered: their records do not keep each leg's fill."""
    if not applies(kind):
        raise ReferenceError_("trade-level reconciliation covers cash and futures, not %s" % kind)
    problems, by = [], {}

    def bad(t, what, **kw):
        by[what] = by.get(what, 0) + 1
        problems.append(dict({"symbol": t["symbol"], "entry_date": str(t["entry_date"]), "problem": what}, **kw))

    for t in trades:
        segment, cost = _futures_expected(t, ds.bars[t["symbol"]]) if kind == "futures" else _cash_expected(t)
        if t["segment"] != segment:
            bad(t, "wrong segment", charged_as=t["segment"], should_be=segment)
        if abs(t["costs"] - cost) > TOL_INR:
            bad(t, "costs differ", charged=t["costs"], reference=round(cost, 4))
        if abs(t["net"] - (t["gross"] - t["costs"])) > TOL_INR:
            bad(t, "costs not subtracted", gross=t["gross"], costs=t["costs"], net=t["net"])
        per_r = t["risk"] * t["shares"]
        if per_r > 0 and abs(t["r_net"] - (t["gross"] - cost) / per_r) > TOL_R + TOL_INR / per_r:
            bad(t, "net R wrong", r_net=t["r_net"], reference=round((t["gross"] - cost) / per_r, 6))
    return {"clean": not problems, "checked": len(trades), "problems_total": len(problems), "by_problem": by,
            "shown": problems[:MAX_SHOWN]}


def sweep_dates():
    """Every date a reference rate starts, the day before each, and the first of every month from the start to 2026-12."""
    ds = {START}
    for tables in (list(EXCHANGE.values()), [v[1] for v in STT.values()]):
        for table in tables:
            for start, _ in table:
                d = _d(start)
                ds.update({d, d - _dt.timedelta(days=1)} if d > START else {d})
    y, m = 2020, 7
    while (y, m) <= (2026, 12):
        ds.add(_dt.date(y, m, 1))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return sorted(ds)


SWEEP_VALUES = (0.0, 500.0, 10_000.0, 66_666.0, 66_667.0, 100_000.0, 1_000_000.0, 5_000_000.0)


def sweep(order_costs, schedule="zerodha_nse"):
    """Compare `order_costs` (india_quant.costs.order_costs) with the reference on every segment, side, sweep date and value.
    -> {clean, compared, problems_total, worst, shown}."""
    problems, n, worst = [], 0, 0.0
    for seg in STT:
        for side in ("buy", "sell"):
            for d in sweep_dates():
                for v in SWEEP_VALUES:
                    ref = reference_order(seg, d, side, v)
                    got = order_costs(seg, d, side, v, schedule).components
                    n += 1
                    for c in COMPONENTS:
                        diff = abs(got.get(c, 0.0) - ref[c])
                        worst = max(worst, diff)
                        if diff > 1e-6:
                            problems.append({"segment": seg, "date": str(d), "side": side, "value": v, "component": c,
                                             "engine": got.get(c, 0.0), "reference": ref[c]})
    return {"clean": not problems, "compared": n, "problems_total": len(problems), "worst_inr": worst, "shown": problems[:MAX_SHOWN]}


# ---------------------------------------------------------------- a real contract note (fix plan B5)

NOTE_FIELDS = ("date", "segment", "side", "value") + COMPONENTS
NOTE_TOLERANCE_INR = 1.0          # "to the rupee": each charge of each order within Rs 1, and the note's total within Rs 1


def read_note(path):
    """A contract note typed into CSV, one row per executed order: date (YYYY-MM-DD), segment (cash_intraday,
    cash_delivery, futures, options), side (buy / sell), value (Rs; premium value for options), then each charge in Rs
    exactly as the note prints it (brokerage, stt, exchange, sebi, stamp, dp, gst; 0 or blank when the note shows none).
    The broker's note is the user's document: it is read from a local file, never fetched, and no account detail is kept."""
    import csv
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for k, r in enumerate(csv.DictReader(fh), 2):
            missing = [f for f in ("date", "segment", "side", "value") if not (r.get(f) or "").strip()]
            if missing:
                raise ReferenceError_("%s line %d: no %s" % (path, k, ", ".join(missing)))
            row = {"line": k, "date": _d(r["date"].strip()), "segment": r["segment"].strip(), "side": r["side"].strip().lower(),
                   "value": float(r["value"])}
            for c in COMPONENTS:
                row[c] = float(r.get(c) or 0.0)
            rows.append(row)
    if not rows:
        raise ReferenceError_("%s has no orders" % path)
    return rows


def reconcile_note(rows, schedule, order_costs=None):
    """Every order of a contract note priced by `schedule` and compared charge by charge. -> {reconciled, orders,
    total_note, total_model, worst, differences}. reconciled: every charge within NOTE_TOLERANCE_INR and the totals too.
    Only a reconciled note may move a schedule from secondary to primary (by hand, with the note's date recorded)."""
    if order_costs is None:
        from .. import costs as C
        order_costs = C.order_costs
    diffs, tn, tm, worst = [], 0.0, 0.0, 0.0
    for r in rows:
        got = order_costs(r["segment"], r["date"], r["side"], r["value"], schedule).components
        for c in COMPONENTS:
            d = got.get(c, 0.0) - r[c]
            worst = max(worst, abs(d))
            tn += r[c]
            tm += got.get(c, 0.0)
            if abs(d) > NOTE_TOLERANCE_INR:
                diffs.append({"line": r["line"], "component": c, "note": r[c], "model": round(got.get(c, 0.0), 4),
                              "difference": round(d, 4)})
    ok = not diffs and abs(tn - tm) <= NOTE_TOLERANCE_INR
    return {"schedule": schedule, "reconciled": ok, "orders": len(rows), "total_note": round(tn, 2),
            "total_model": round(tm, 2), "worst_inr": round(worst, 4), "differences": diffs[:MAX_SHOWN],
            "differences_total": len(diffs)}


def main(argv=None):
    import argparse
    import json
    ap = argparse.ArgumentParser(prog="python -m india_quant.research.cost_check")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("note", help="reconcile a contract note (CSV, see read_note) against a cost schedule")
    n.add_argument("file")
    n.add_argument("--schedule", default="kotak_neo:api")
    sub.add_parser("sweep", help="the Zerodha schedule against the independent reference")
    a = ap.parse_args(argv)
    if a.cmd == "sweep":
        from .. import costs as C
        r = sweep(C.order_costs)
    else:
        r = reconcile_note(read_note(a.file), a.schedule)
    print(json.dumps(r, indent=1, default=str))
    return 0 if r.get("reconciled", r.get("clean")) else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
