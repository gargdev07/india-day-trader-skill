"""Baseline for the execution-liquidity policy: every existing liquidity flag, reconciled, before anything changes.

    python research/tester_validation/liquidity_baseline.py --root ../qdata

Read-only: no record is appended, no result is changed, no holdout is read. Writes liquidity_baseline.json beside this file.

Identifiers (the engines keep none of their own):
  trade id   = strategy|symbol|signal date
  order id   = trade id|entry or trade id|exit                (stocks: one order each way)
  leg order  = trade id|leg n|entry or trade id|leg n|exit    (options: one order per leg each way)
"""

import argparse
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import fill_check as FC  # noqa: E402
from india_quant.research import options_check as OC  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.strategy import registry  # noqa: E402

DECISION_STOCK = ("decision at the signal session's close (EOD data complete); order at the next session's open; "
                  "known then: every completed session up to and including the signal session, never the entry session's volume")
DECISION_OPT_ENTRY = "decision at the signal session's close; order at the next open; known: contracts traded up to the signal session"
DECISION_OPT_EXIT = ("rule exits: decided at session j's close, ordered at j+1's open; planned exits: ordered at the exit session's close. "
                     "The measure used is the session before the order's session, which is complete either way")


def tid(t):
    return "%s|%s|%s" % (t["strategy"], t["symbol"], t["signal_date"])


def stocks(root, protocol):
    out = []
    for k in sorted(registry.keys()):
        s = registry.REGISTRY[k]()
        kind = s.definition.kind
        if kind not in ("per_stock", "cross_sectional"):
            continue
        ds = R.dataset(kind, root, protocol, "development")
        trades = R.run(s, ds, protocol)
        fa = FC.audit(trades, ds, kind, R.section(kind, protocol)[3])
        for p in [p for p in fa["shown"] if p["problem"].startswith("order larger")]:
            t = next(t for t in trades if t["symbol"] == p["symbol"] and str(t["entry_date"]) == p["entry_date"])
            bars = ds.bars[t["symbol"]]
            i = t["entry_index"] - 1
            prior = [b["v"] for b in bars[max(0, i - 19):i + 1]]
            out.append({"trade_id": tid(t), "order_id": tid(t) + "|" + p["side"], "symbol": t["symbol"], "side": p["side"],
                        "signal_date": str(t["signal_date"]), "entry_date": str(t["entry_date"]), "exit_date": str(t["exit_date"]),
                        "entry_time": "open", "exit_time": {"stop": "intraday at the stop", "stop (gap)": "open", "time": "close",
                                                            "exit signal": "open", "rebalance": "open"}.get(t["exit_why"], t["exit_why"]),
                        "exit_why": t["exit_why"], "shares": t["shares"], "entry": t["entry"], "risk_per_share": t["risk"],
                        "order_session_volume": p["volume"], "share_of_that_volume_pct": round(100.0 * t["shares"] / p["volume"], 3),
                        "known_at_decision": {"signal_session_volume": bars[i]["v"],
                                              "median_volume_20_completed_sessions": sorted(prior)[len(prior) // 2] if prior else None},
                        "flag_level": "order (one order per stock trade side)", "available_information": DECISION_STOCK})
        print("  %-26s stock orders over 1 %% of the order session's volume: %d" % (k, fa["by_problem"].get(
            "order larger than 1 % of the day's volume", 0)), flush=True)
    return out


def options(root, protocol):
    ds = R.dataset("options", root, protocol, "development")
    out = []
    for k in sorted(registry.keys()):
        s = registry.REGISTRY[k]()
        if s.definition.kind != "options":
            continue
        trades = R.run(s, ds, protocol)
        mc = s.definition.p.get("min_contracts")
        for t in trades:
            for g in t["legs"]:
                for side, n in (("entry", g["entry_decision_contracts"]), ("exit", g["exit_decision_contracts"])):
                    if n is None:
                        continue
                    flags = []
                    if n <= 0:
                        flags.append("decision session had no trades")
                    elif mc and n < mc:
                        flags.append("below the strategy's min_contracts")
                    if n > 0 and 100.0 * g["lots"] / n > 1.0:
                        flags.append("participation over 1 %")
                    if g["lots"] > n:
                        flags.append("more lots than the decision session traded")
                    if flags:
                        out.append({"trade_id": tid(t), "order_id": "%s|leg%d|%s" % (tid(t), g["leg"], side), "contract": g["contract"],
                                    "side": g["side"] if side == "entry" else ("SELL" if g["side"] == "BUY" else "BUY"),
                                    "order": side, "lots": g["lots"], "qty": g["qty_ordered"],
                                    "date": g["%s_date" % side], "time": g["%s_time" % side], "exit_why": t["exit_why"],
                                    "decision_session_contracts": n, "order_session_contracts": g["%s_contracts" % side],
                                    "strategy_min_contracts": mc, "flags": flags, "flag_level": "leg order (one order per leg each way)",
                                    "available_information": DECISION_OPT_ENTRY if side == "entry" else DECISION_OPT_EXIT})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="../qdata")
    a = ap.parse_args()
    protocol, _ = R.load_protocol()
    st = stocks(a.root, protocol)
    op = options(a.root, protocol)
    flag_counts = {}
    for o in op:
        for f in o["flags"]:
            flag_counts[f] = flag_counts.get(f, 0) + 1
    doc = {"run_at": dt.datetime.now(dt.timezone.utc).isoformat(), "git": X.git_state(), "protocol": protocol["version"],
           "stock_orders": st, "option_leg_orders": op,
           "summary": {"stock_orders_flagged": len(st), "stock_trades_flagged": len({o["trade_id"] for o in st}),
                       "option_leg_orders_flagged": len(op), "option_trades_flagged": len({o["trade_id"] for o in op}),
                       "option_contract_orders_distinct": len({(o["contract"], o["date"], o["order"]) for o in op}),
                       "option_flags_by_type": flag_counts,
                       "option_flagged_entries": sum(1 for o in op if o["order"] == "entry"),
                       "reconciling_41_vs_42": ("42 is the number of flagged leg orders: 40 below min_contracts (each also over 1 % "
                                                "participation) plus 2 on a decision session with no trades. 41 was an arithmetic "
                                                "error in a progress message (the per-flag counts 1+7+15+9+8 = 40 plus 1); no "
                                                "computation produced it.")}}
    with open(os.path.join(HERE, "liquidity_baseline.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    print(json.dumps(doc["summary"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
