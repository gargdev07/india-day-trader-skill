"""Are the fills realistic? Every cash and futures trade is checked against its own bars (PREREGISTRATION_6_fills.md).

A fill the market could not give makes any strategy look better, and nothing in the returns shows it. For each trade:
the entry is the open after the signal bar, plus slippage; every exit is a price its bar traded, and follows the rule its
reason names (a stop gapped through fills at the open, never at the stop; a timed exit at the close...); no earlier bar
reached the stop; and, for stocks, both bars traded volume and the order is at most MAX_PARTICIPATION_PCT of it.
Options are not covered: their records do not keep each leg's fill. Futures volume is in the processed data but
not in the futures series, so futures orders are not checked against volume.
"""

import bisect

MAX_PARTICIPATION_PCT = 1.0
TOL = 0.011                      # trades round prices to the paisa
MAX_SHOWN = 20
OPEN_RULES = ("stop (gap)", "target (gap)", "exit signal", "rebalance", "time (first trade after a halt)")
CLOSE_RULES = ("time", "data ended")


def _residual_slip():
    from .. import liquidity as L
    return L.policy()["stock"]["residual_slippage_bps"] / 1e4


def applies(kind):
    return kind in ("per_stock", "cross_sectional", "futures")


def audit(trades, ds, kind, slip_bps):
    """-> {clean, checked, problems_total, by_problem, shown}."""
    if not applies(kind):
        raise ValueError("fill audit covers cash and futures, not %s" % kind)
    slip = slip_bps / 1e4
    problems, by = [], {}

    def bad(t, what, **kw):
        by[what] = by.get(what, 0) + 1
        problems.append(dict({"symbol": t["symbol"], "entry_date": str(t["entry_date"]), "problem": what}, **kw))

    for t in trades:
        bars = ds.bars[t["symbol"]]
        s = -1 if t.get("direction") == "short" else 1
        e, x = t["entry_index"], t["exit_index"]
        if not (0 < e <= x < len(bars)) or bars[e]["d"] != t["entry_date"] or bars[x]["d"] != t["exit_date"]:
            bad(t, "dates do not match the bars")
            continue
        sig = bisect.bisect_left([b["d"] for b in bars[max(0, e - 3):e + 1]], t["signal_date"]) + max(0, e - 3)
        if sig != e - 1 or bars[sig]["d"] != t["signal_date"]:
            bad(t, "entry is not the session after the signal")
        if abs(t["entry"] - bars[e]["o"] * (1 + s * slip)) > TOL:
            bad(t, "entry is not the next open plus slippage", entry=t["entry"], open=bars[e]["o"])
        why, stop, target = t["exit_why"], t["stop"], t.get("target")
        fills = t.get("exit_fills")
        if fills:                                   # engine 5: a split exit; the rule fill is checked below, the rest here
            rslip = _residual_slip()
            if sum(f["qty"] for f in fills) != t["shares"]:
                bad(t, "exit fills do not add up to the position", fills=sum(f["qty"] for f in fills), shares=t["shares"])
            for f in fills[1:] if fills[0]["how"] == why else fills:
                fb = bars[f["index"]]
                ref = fb["c"] if "last close" in f["how"] else fb["o"]
                if abs(f["price"] - round(ref * (1 - rslip), 2)) > TOL:
                    bad(t, "residual fill not at its open less residual slippage", date=str(fb["d"]), price=f["price"], open=fb["o"])
                if "v" in fb and f["qty"] > (fb.get("v") or 0) * MAX_PARTICIPATION_PCT / 100:
                    bad(t, "order larger than %g %% of the day's volume" % MAX_PARTICIPATION_PCT, side="residual exit", shares=f["qty"],
                        volume=fb.get("v"))
            rule = fills[0] if fills[0]["how"] == why else None
            x = t.get("rule_exit_index", fills[0]["index"]) if rule is None else rule["index"]
            exit_px, exit_qty = (rule["price"], rule["qty"]) if rule else (None, 0)
        else:
            exit_px, exit_qty = t["exit"], t["shares"]
        b = bars[x]
        tol = TOL / (1 - s * slip) + 1e-9
        raw = exit_px / (1 - s * slip) if exit_px is not None else None
        if raw is not None and not (b["l"] - tol <= raw <= b["h"] + tol):
            bad(t, "exit outside the bar's range", exit_before_slippage=round(raw, 4), low=b["l"], high=b["h"])
        if why in OPEN_RULES:
            want = b["o"]
        elif why in CLOSE_RULES:
            want = b["c"]
        elif why == "stop":
            want = stop
        elif why == "target":
            want = target
        else:
            want = None
        if want is None:
            bad(t, "unknown exit reason", why=why)
        elif raw is not None and abs(raw - want) > tol:
            bad(t, "exit price breaks its rule", why=why, exit_before_slippage=round(raw, 4), rule_price=want)
        o = t["entry"] if x == e else b["o"]
        if stop is None:                               # no stop at all (momentum v2): no stop rule to break
            past = lambda p: False                     # noqa: E731
        else:
            past = (lambda p: p <= stop) if s > 0 else (lambda p: p >= stop)
        if why == "stop" and past(o):
            bad(t, "stop filled at the stop though the open was already through it", open=b["o"], stop=stop)
        if why == "stop (gap)" and not past(b["o"]):
            bad(t, "gap stop with no gap", open=b["o"], stop=stop)
        if target is not None:
            beyond = (lambda p: p >= target) if s > 0 else (lambda p: p <= target)
            if why == "target" and x > e and beyond(b["o"]):
                bad(t, "target filled at the target though the open was beyond it", open=b["o"], target=target)
        for j in range(e, x):
            if past(bars[j]["l"] if s > 0 else bars[j]["h"]):
                bad(t, "held through a stop", stop=stop, date=str(bars[j]["d"]))
                break
        if "v" in b:
            for k, label, qty in ((e, "entry", t["shares"]), (x, "exit", exit_qty)):
                v = bars[k].get("v") or 0
                if qty <= 0:
                    continue
                if v <= 0:
                    bad(t, "filled on a day with no volume", side=label, date=str(bars[k]["d"]))
                elif qty > v * MAX_PARTICIPATION_PCT / 100:
                    bad(t, "order larger than %g %% of the day's volume" % MAX_PARTICIPATION_PCT, side=label, shares=qty, volume=v)
    return {"clean": not problems, "checked": len(trades), "problems_total": len(problems), "by_problem": by, "shown": problems[:MAX_SHOWN]}
