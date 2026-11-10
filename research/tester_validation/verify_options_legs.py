"""Options leg-level accounting (protocol v16): prove the recorded options results are unchanged and audit every leg.

    python research/tester_validation/verify_options_legs.py --root ../qdata

For each options strategy, development period only (no holdout is read): its trades now are compared, column by column, with
its latest recorded trades file; the development gate is re-judged (look-ahead audit left out: it is not affected) and every
check recorded before is compared; the two new leg-level checks and the liquidity measurement are reported. Nothing is
appended to the experiment registry and no status moves. Writes options_legs_results.json beside this file.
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
from india_quant.strategy import registry  # noqa: E402

COLS = ["symbol", "signal_date", "entry_date", "exit_date", "direction", "entry", "exit", "exit_why", "shares", "expiry", "strikes",
        "stale_legs", "r", "r_net", "gross", "costs", "net", "turnover_inr"]
NEW = ("fills realistic", "costs reconcile")


def _norm(v):
    return "" if v is None else str(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="../qdata")
    a = ap.parse_args()
    protocol, _ = R.load_protocol()
    recs = X.read()
    ds = R.dataset("options", a.root, protocol, "development")
    out = {"run_at": dt.datetime.now(dt.timezone.utc).isoformat(), "git": X.git_state(), "protocol": protocol["version"], "strategies": {}}
    for k in sorted(registry.keys()):
        s = registry.REGISTRY[k]()
        if s.definition.kind != "options":
            continue
        mine = [r for r in recs if r["strategy"] == k and r["kind"] in ("revision_development", "development", "reference")]
        rec = mine[-1]
        with gzip.open(rec["trades_file"], "rt", encoding="utf-8") as fh:
            old = sorted(tuple(_norm(r[c]) for c in COLS) for r in csv.DictReader(fh))
        trades, st, checks, verdict = R.judge_development(s, ds, protocol, look_ahead=False)
        now = sorted(tuple(_norm(t.get(c)) for c in COLS) for t in trades)
        before = {c["name"]: (c["value"], c["pass"]) for c in rec["checks"] if c["name"] != "no look-ahead"}
        after = {c["name"]: (c["value"], c["pass"]) for c in checks if c["name"] not in NEW}
        new = {c["name"]: {"value": c["value"], "pass": c["pass"]} for c in checks if c["name"] in NEW}
        row = {"record": rec["id"], "trades": len(trades), "trades_identical": old == now,
               "recorded_checks_identical": json.loads(json.dumps(before, default=str)) == json.loads(json.dumps(after, default=str)),
               "recorded_verdict": rec["verdict"], "new_checks": new, "legs": sum(len(t["legs"]) for t in trades),
               "reconciliation": st["cost_reconciliation"]["by_problem"], "fills": st["fill_audit"]["by_problem"],
               "liquidity": st["options_liquidity"]}
        if not row["trades_identical"]:
            row["first_difference"] = next(([x, y] for x, y in zip(old, now) if x != y), None)
        out["strategies"][k] = row
        print("  %-28s trades=%d identical=%s checks_identical=%s new=%s liquidity=%s" % (
            k, len(trades), row["trades_identical"], row["recorded_checks_identical"], {n: v["pass"] for n, v in new.items()},
            row["liquidity"]["flags"]), flush=True)
    v = out["strategies"].values()
    out["summary"] = {"strategies": len(out["strategies"]), "trades": sum(r["trades"] for r in v), "legs": sum(r["legs"] for r in v),
                      "all_trades_identical": all(r["trades_identical"] for r in v),
                      "all_recorded_checks_identical": all(r["recorded_checks_identical"] for r in v),
                      "all_new_checks_pass": all(c["pass"] for r in v for c in r["new_checks"].values()),
                      "liquidity_flags": {f: sum(r["liquidity"]["flags"].get(f, 0) for r in v) for f in
                                          sorted({f for r in v for f in r["liquidity"]["flags"]})},
                      "liquidity_orders": sum(r["liquidity"]["orders"] for r in v)}
    print(json.dumps(out["summary"], indent=1))
    with open(os.path.join(HERE, "options_legs_results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
