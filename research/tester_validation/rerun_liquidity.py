"""Execution-liquidity revision (PREREGISTRATION_7_liquidity.md, protocol v17, engine 5).

    python research/tester_validation/rerun_liquidity.py --root ../qdata

1. Every cash and options strategy's development trades under the frozen policy are compared with its latest recorded run
   (shares, prices, costs, net R). Only a strategy whose trades change is affected; futures are not touched by the policy.
2. Affected strategies get revisions (revision_development; revision_validation where the staged strategy passes its
   performance checks), appended beside the originals. No status moves; no holdout is read.
3. Before and after, per affected strategy: trades, average net R, net P&L, profit factor, maximum drawdown in R, costs, plus
   skipped entries, split stock exits and late option legs.
4. ESTIMATED execution-cost scenarios (base, adverse, severe) and the 60-session robustness lookback: reported only.
Writes liquidity_revision.json beside this file.
"""

import argparse
import contextlib
import csv
import datetime as dt
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from india_quant import liquidity as L  # noqa: E402
from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.strategy import registry, sim  # noqa: E402

PERF_EXCLUDED = ("no look-ahead", "no survivorship gap", "costs reconcile", "fills realistic")
KEY_COLS = ("symbol", "signal_date", "entry_date", "exit_date", "entry", "exit", "shares", "costs", "r_net")


def _rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _key(t):
    out = []
    for c in KEY_COLS:
        v = t.get(c)
        try:
            out.append(round(float(v), 4))
        except (TypeError, ValueError):
            out.append(str(v))
    return tuple(out)


def metrics(rows):
    """trades, average net R, net Rs, profit factor, max drawdown in R (by exit date), costs Rs."""
    rs = [float(t["r_net"]) for t in rows]
    if not rs:
        return {"trades": 0}
    wins, losses = sum(r for r in rs if r > 0), -sum(r for r in rs if r < 0)
    eq = peak = dd = 0.0
    for t in sorted(rows, key=lambda t: (str(t["exit_date"]), str(t["symbol"]))):
        eq += float(t["r_net"])
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
    return {"trades": len(rs), "avg_r_net": round(sum(rs) / len(rs), 4), "net_inr": round(sum(float(t["net"]) for t in rows), 2),
            "profit_factor": round(wins / losses, 3) if losses else None, "max_dd_r": round(dd, 2),
            "costs_inr": round(sum(float(t["costs"]) for t in rows), 2)}


def latest(recs, key):
    mine = [r for r in recs if r["strategy"] == key]
    dev = [r for r in mine if r["kind"] in ("revision_development", "development", "reference")]
    val = [r for r in mine if r["kind"] in ("revision_validation", "validation")]
    return (dev[-1] if dev else None), (val[-1] if val else None), "development" not in {r["kind"] for r in mine}


@contextlib.contextmanager
def policy_override(**kw):
    """For the reported-only comparisons: the frozen policy with one setting changed, restored afterwards."""
    L.policy()
    saved = json.loads(json.dumps(L._POLICY))
    for k, v in kw.items():
        if k == "thin_slippage_bps":
            L._POLICY["options"]["thin_slippage_bps"] = v
        else:
            L._POLICY[k] = v
    try:
        yield
    finally:
        L._POLICY.clear()
        L._POLICY.update(saved)


def scenario_rows(s, ds, protocol, kind):
    pol = L.policy()
    out = {}
    for name in ("base", "adverse", "severe"):
        sc = pol["scenarios"][name]
        slip = sc["options_slippage_bps"] if kind == "options" else sc["cash_slippage_bps"]
        with policy_override(thin_slippage_bps=slip * sc["thin_multiple"]):
            out[name] = metrics(R.run(s, ds, protocol, slip_bps=slip))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="../qdata")
    a = ap.parse_args()
    protocol, _ = R.load_protocol()
    recs = X.read()
    report = {"run_at": dt.datetime.now(dt.timezone.utc).isoformat(), "git": X.git_state(), "protocol": protocol["version"],
              "engine_version": sim.ENGINE_VERSION, "policy_version": L.policy()["version"], "strategies": {},
              "scenarios_note": "ESTIMATED execution costs: slippage levels are assumptions from the protocol's stress ladder, not measurements"}
    datasets = {}
    for k in sorted(registry.keys()):
        s = registry.REGISTRY[k]()
        kind = s.definition.kind
        if kind not in ("per_stock", "cross_sectional", "options"):
            continue
        dkey = "options" if kind == "options" else "cash"
        if dkey not in datasets:
            datasets[dkey] = R.dataset(kind, a.root, protocol, "development")
        ds = datasets[dkey]
        dev, val, reference = latest(recs, k)
        old = _rows(dev["trades_file"])
        trades = R.run(s, ds, protocol)
        changed = len(set(map(_key, old)) ^ set(map(_key, trades)))
        row = {"was": dict(metrics(old), record=dev["id"], development=dev["verdict"], validation=(val or {}).get("verdict")),
               "now_trades": metrics(trades), "trades_changed": changed,
               "skipped_entries": len(R.SKIPPED.get(k, [])) if kind != "options" else None,
               "split_stock_exits": sum(1 for t in trades if t.get("exit_fills")),
               "late_option_legs": sum(1 for t in trades for g in t.get("legs") or [] if g.get("exit_delayed_sessions")),
               "liquidity_bound_entries": sum(1 for t in trades if (t.get("sizing") or {}).get("binding") == "liquidity")}
        if changed:
            rec, _ = R.development(s.definition.id, a.root, reference=reference, revision=True)
            perf = all(c["pass"] for c in rec["checks"] if c["name"] not in PERF_EXCLUDED)
            row["now"] = {"record": rec["id"], "development": rec["verdict"], "performance": "PASS" if perf else "FAIL",
                          "failed": [c["name"] for c in rec["checks"] if not c["pass"]]}
            if perf and not reference:
                vrec, _ = R.validation(s.definition.id, a.root, revision=True)
                row["now"]["validation"] = vrec["verdict"]
                row["now"]["validation_failed"] = [c["name"] for c in vrec["checks"] if not c["pass"]]
            row["scenarios_estimated"] = scenario_rows(s, ds, protocol, kind)
            if kind != "options":
                with policy_override(lookback_sessions=L.policy()["robustness_lookback_sessions"]):
                    row["robustness_60_sessions"] = metrics(R.run(s, ds, protocol))
        report["strategies"][k] = row
        print("  %-26s changed=%-5d %s" % (k, changed, json.dumps({x: row[x] for x in ("now_trades", "skipped_entries", "split_stock_exits",
                                                                                    "late_option_legs")}, default=str)), flush=True)
    report["affected"] = sorted(k for k, v in report["strategies"].items() if v["trades_changed"])
    with open(os.path.join(HERE, "liquidity_revision.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    R.leaderboard()
    print("affected:", report["affected"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
