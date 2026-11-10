"""EQ-series gap correction (protocol v15, engine 4): re-run only the research experiments whose trades change.

    python research/tester_validation/rerun_eq_series.py --root ../qdata

1. For every cash strategy, the development trades on the corrected data are compared with its latest recorded run.
   Only a strategy whose trades differ is affected.
2. Each affected strategy gets a revision (kinds revision_development, and revision_validation where it passes the
   performance checks and went through the staged process), appended beside the originals, which stay. No status
   moves; no holdout is read; futures and options are untouched.
3. The 82 trades of the original gap measurement (eq_gap_results.json, kept as it was) are traced into the corrected
   runs.
Writes eq_series_revision.json beside this file.
"""

import argparse
import bisect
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

GAP_SESSIONS = 10
ORIGINAL_13 = ("breakout_20d", "bull_flag", "high52_trend", "momentum_12_1", "oversold", "oversold_bounce", "reclaim_ma20", "rs_momentum",
               "rsi2_trend", "rvol_breakout", "sector_momentum", "trend_pullback", "volatility_expansion")
PERF_EXCLUDED = ("no look-ahead", "no survivorship gap", "costs reconcile", "fills realistic")


def _rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _key(t):
    return (t["symbol"], str(t["signal_date"]), str(t["exit_date"]), round(float(t["r_net"]), 4))


def latest(recs, key):
    mine = [r for r in recs if r["strategy"] == key]
    dev = [r for r in mine if r["kind"] in ("revision_development", "development", "reference")]
    val = [r for r in mine if r["kind"] in ("revision_validation", "validation")]
    return (dev[-1] if dev else None), (val[-1] if val else None), "development" not in {r["kind"] for r in mine}


def gap_trades(trades, ds, sessions):
    """Trades held across more than GAP_SESSIONS sessions with no bar in any series (EQ, BE or BZ)."""
    out = []
    for t in trades:
        held = [b["d"] for b in ds.bars[t["symbol"]] if t["entry_date"] <= b["d"] <= t["exit_date"]]
        widest = max((bisect.bisect_left(sessions, b) - bisect.bisect_left(sessions, a) for a, b in zip(held, held[1:])), default=1) - 1
        if widest > GAP_SESSIONS:
            out.append((t["symbol"], str(t["entry_date"]), widest, t["r_net"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="../qdata")
    a = ap.parse_args()
    protocol, psha = R.load_protocol()
    recs = X.read()
    orig82 = json.load(open(os.path.join(HERE, "eq_gap_trades_original.json"), encoding="utf-8"))
    trace = []
    cash = [registry.REGISTRY[k]() for k in sorted(registry.keys()) if registry.REGISTRY[k]().definition.kind in ("per_stock", "cross_sectional")]
    ds = R.dataset("per_stock", a.root, protocol, "development")
    sessions = sorted({b["d"] for bl in ds.bars.values() for b in bl})
    report = {"run_at": dt.datetime.now(dt.timezone.utc).isoformat(), "git": X.git_state(), "protocol": protocol["version"],
              "engine_version": sim.ENGINE_VERSION, "data": {k: v for k, v in ds.manifest.items() if k.endswith("sha256")}, "strategies": {}}
    traced_old, traced_new, traced_found, traced_missing = 0.0, 0.0, 0, []
    for s in cash:
        key, sid = s.definition.key(), s.definition.id
        dev, val, reference = latest(recs, key)
        trades = R.run(s, ds, protocol)
        old = _rows(dev["trades_file"]) if dev and dev.get("trades_file") and os.path.exists(dev["trades_file"]) else None
        changed = None if old is None else len(set(map(_key, old)) ^ set(map(_key, trades)))
        row = {"was": {"record": dev["id"] if dev else None, "kind": dev["kind"] if dev else None, "trades": (dev or {}).get("metrics", {}).get("trades"),
                       "avg_r_net": (dev or {}).get("metrics", {}).get("avg_r_net"), "development": (dev or {}).get("verdict"),
                       "validation": (val or {}).get("verdict")},
               "trades_changed": changed, "still_held_through_gaps": len(gap_trades(trades, ds, sessions))}
        by_entry = {(t["symbol"], str(t["entry_date"])): t for t in trades}
        for o in [o for o in orig82["rows"] if o["strategy"] == key]:   # the original 82, traced into the corrected run
            traced_old += o["r_net"]
            t = by_entry.get((o["symbol"], o["entry_date"]))
            if t is None:
                traced_missing.append((key, o["symbol"], o["entry_date"], o["r_net"]))
            else:
                traced_found += 1
                traced_new += t["r_net"]
                trace.append({"strategy": key, "symbol": o["symbol"], "entry_date": o["entry_date"], "was_exit": o["exit_date"],
                              "was_why": o["exit_why"], "was_r_net": o["r_net"], "now_exit": str(t["exit_date"]), "now_why": t["exit_why"],
                              "now_r_net": t["r_net"]})
        if changed:
            rec, _ = R.development(sid, a.root, reference=reference, revision=True)
            perf = all(c["pass"] for c in rec["checks"] if c["name"] not in PERF_EXCLUDED)
            row["now"] = {"record": rec["id"], "trades": rec["metrics"].get("trades"), "avg_r_net": rec["metrics"].get("avg_r_net"),
                          "development": rec["verdict"], "performance": "PASS" if perf else "FAIL",
                          "failed": [c["name"] for c in rec["checks"] if not c["pass"]]}
            if perf and not reference:
                vrec, _ = R.validation(sid, a.root, revision=True)
                row["now"]["validation"] = vrec["verdict"]
                row["now"]["validation_failed"] = [c["name"] for c in vrec["checks"] if not c["pass"]]
        report["strategies"][key] = row
        print("  %-26s changed=%s %s" % (key, changed, json.dumps(row.get("now", "unaffected"), default=str)), flush=True)
    report["original_82"] = {"trades": orig82["trades"], "sum_r_net_was": round(traced_old, 3), "found_in_corrected_runs": traced_found,
                             "their_sum_r_net_now": round(traced_new, 3), "no_longer_traded": traced_missing,
                             "no_longer_traded_sum_r_was": round(sum(m[3] for m in traced_missing), 3), "trades": trace}
    print(json.dumps({k: v for k, v in report["original_82"].items() if k != "trades"}, default=str))
    with open(os.path.join(HERE, "eq_series_revision.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    R.leaderboard()
    return 0


if __name__ == "__main__":
    sys.exit(main())
