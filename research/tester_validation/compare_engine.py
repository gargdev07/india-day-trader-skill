"""Criterion R2 of the engine repair: every trade that changed since engine 1 must be explained.

    python research/tester_validation/compare_engine.py --root ../qdata

Reads the trade files of the last revision on engine 1 and the latest revision, compares them trade by trade, and tests each
difference against the repair that should explain it. Writes engine_repair_results.json beside this file. See the addendum in
PREREGISTRATION_3_engine_repair.md for why a removed trade must lie near the end of the data, and for options.
"""

import argparse
import csv
import datetime as dt
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.strategy import registry, sim  # noqa: E402

TAIL_DAYS = 120          # a position that could not finish opened within this many calendar days of the data's end
LONG_HOLD_DAYS = 45      # longer than any monthly hold on a stock that kept trading in EQ


def rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return {(t["symbol"], t["signal_date"]): t for t in csv.DictReader(fh)}


def day(x):
    return dt.date.fromisoformat(x[:10])


def explain_monthly(key, old, new, ds, rebal):
    """Why a monthly trade differs, or None. key = (symbol, signal date)."""
    sym, sig = key[0], day(key[1])
    later = [d for d in rebal if d > sig]
    if not later:
        return "final rebalance"
    bars = {b["d"] for b in ds.bars[sym]}
    if later[0] not in bars:
        return "no bar on the next rebalance date"
    return None


def explain_tail(key, new_rows, end):
    """A removed trade is explained if it opened after a position the data could not finish: it lies near the end of the
    data and nothing remains after it. Without the first test, an engine that stopped early would pass."""
    after = [k for k in new_rows if k[0] == key[0] and day(k[1]) >= day(key[1])]
    return "opened after an unfinished position" if not after and (end - day(key[1])).days <= TAIL_DAYS else None


def explain_option(key, old, new):
    """Engine 1 threw away a position with a leg outside the stored band and tried again on the same expiry. So a trade may
    appear (the kept position, which has a priced leg) and a later one on that expiry may go (the retry)."""
    if key in new and key not in old:
        return "kept: a leg left the stored strike band" if int(new[key].get("stale_legs") or 0) > 0 else None
    t = old[key]
    same = [k for k in new if k[0] == key[0] and new[k].get("expiry") == t.get("expiry") and day(k[1]) < day(key[1])]
    return "a retry of a position engine 1 threw away" if same else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="../qdata")
    a = ap.parse_args()
    protocol, _ = R.load_protocol()
    recs = X.read()
    cash = R.dataset("per_stock", a.root, protocol, "development")
    out, unexplained = {}, []
    end = R.D.periods(protocol)["development"][2]
    for key in sorted({r["strategy"] for r in recs if r.get("engine_version") == sim.ENGINE_VERSION and r["kind"] == "revision_development"}):
        sid = key.split("@")[0]
        s = registry.get(sid)
        before = [r for r in recs if r["strategy"] == key and r["kind"] in ("revision_development", "development", "reference") and r.get("engine_version", 1) == 1][-1]
        after = [r for r in recs if r["strategy"] == key and r["kind"] == "revision_development" and r.get("engine_version") == sim.ENGINE_VERSION][-1]
        old, new = rows(before["trades_file"]), rows(after["trades_file"])
        monthly = s.definition.kind == "cross_sectional"
        option = s.definition.kind == "options"
        rebal = s.rebalance_dates(cash.calendar) if monthly else []
        counts, bad = {}, []

        def note(reason, k):
            if reason:
                counts[reason] = counts.get(reason, 0) + 1
            else:
                bad.append(k)

        added = [k for k in new if k not in old]
        removed = [k for k in old if k not in new]
        changed = [k for k in new if k in old and (new[k]["exit_date"], new[k]["exit"], new[k]["r_net"]) != (old[k]["exit_date"], old[k]["exit"], old[k]["r_net"])]
        for k in added + changed:
            if option and k in added:
                note(explain_option(k, old, new), k)
            else:
                note(explain_monthly(k, old, new, cash, rebal) if monthly else None, k)
        for k in removed:
            reason = explain_tail(k, new, end)
            if monthly and not reason:
                reason = explain_monthly(k, old, new, cash, rebal) and "order now lapses"
            if option and not reason:
                reason = explain_option(k, old, new)
            note(reason, k)
        row = {"trades_engine_1": len(old), "trades_engine_2": len(new), "added": len(added), "removed": len(removed), "changed": len(changed), "explained": counts,
               "unexplained": [list(k) for k in bad[:20]], "unexplained_total": len(bad), "avg_r_net_engine_1": before["metrics"].get("avg_r_net"),
               "avg_r_net_engine_2": after["metrics"].get("avg_r_net"), "profit_factor_engine_1": before["metrics"].get("profit_factor"),
               "profit_factor_engine_2": after["metrics"].get("profit_factor"), "verdict_before": before["verdict"], "verdict_after": after["verdict"],
               "failed_after": [c["name"] for c in after["checks"] if not c["pass"]], "look_ahead_after": after["metrics"]["look_ahead_audit"]["by_test"]}
        if monthly:
            short = [float(t["r_net"]) for t in new.values() if (day(t["exit_date"]) - day(t["entry_date"])).days <= LONG_HOLD_DAYS]
            long_ = [t for t in new.values() if (day(t["exit_date"]) - day(t["entry_date"])).days > LONG_HOLD_DAYS]
            row["long_holds"] = {"trades": len(long_), "sum_r_net": round(sum(float(t["r_net"]) for t in long_), 2),
                                 "avg_r_net_without_them": round(sum(short) / len(short), 4)}
        val = [r for r in recs if r["strategy"] == key and r["kind"] == "revision_validation"]
        if val:
            row["validation_engine_1"] = next((r["verdict"] for r in reversed(val) if r.get("engine_version", 1) == 1), None)
            v2 = [r for r in val if r.get("engine_version") == sim.ENGINE_VERSION]
            if v2:
                row["validation_engine_2"] = v2[-1]["verdict"]
                row["validation_failed"] = [c["name"] for c in v2[-1]["checks"] if not c["pass"]]
                row["pbo_engine_2"] = v2[-1]["metrics"]["pbo"]["pbo"]
        out[key] = row
        unexplained += bad
        print("%-27s %6d -> %6d +%d -%d ~%d unexplained %d | avg %s -> %s | %s -> %s %s" % (
            key, len(old), len(new), len(added), len(removed), len(changed), len(bad), row["avg_r_net_engine_1"], row["avg_r_net_engine_2"],
            row["verdict_before"], row["verdict_after"], row["look_ahead_after"] or ""), flush=True)
    doc = {"study": "engine repair", "strategies": out, "unexplained_total": len(unexplained), "R2_pass": not unexplained}
    with open(os.path.join(HERE, "engine_repair_results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    print("strategies %d, unexplained trades %d" % (len(out), len(unexplained)))
    return 0 if not unexplained else 1


if __name__ == "__main__":
    sys.exit(main())
