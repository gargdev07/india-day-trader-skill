"""Pre-registration 9: the single-configuration PBO (S) against the distribution PBO (D) on tester validation 1's 300 runs.

    python research/tester_validation/run_pbo_rule.py [--workers 10]

Synthetic markets only. Writes pbo_rule_results.json beside this file; appends nothing to any registry.
"""

import argparse
import datetime as dt
import json
import multiprocessing as mp
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import stats as S  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
import run_pbo_stability as PS  # noqa: E402
import run_study as RS  # noqa: E402

LIMIT = 0.30
EDGE = ("strong", "strong_thin", "medium", "medium_thin")
NO_EDGE = ("weak", "zero", "zero_thin", "random_on_zero", "random_on_edge", "loser")


def one(job):
    name, seed = job
    sid, edge, prob = RS.SCENARIOS[name]
    protocol, _ = R.load_protocol()
    lo, hi, _ = R.D.periods(protocol)["development"]
    ds, _ = Y.market_dataset(Y.Market(seed=seed, edge_pct=edge, event_prob=prob))
    s = Y.SYNTHETIC[sid]()
    vs = {v: R.run(s if not ov else R.variant_of(s, ov), ds, protocol) for v, ov in R.variants_for(s, Y.GRIDS[sid])}
    single = S.pbo_cscv(vs, lo, hi, protocol["pbo"]["blocks"])["pbo"]
    vals = sorted(p for _, _, p in PS.perturbations(vs, lo, hi) if p is not None)
    return {"scenario": name, "seed": seed, "S": single, "D_median": vals[len(vals) // 2], "D_share_pass": round(sum(p <= LIMIT for p in vals) / len(vals), 3),
            "D_min": vals[0], "D_max": vals[-1], "n": len(vals)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=10)
    a = ap.parse_args()
    rec = {(r["scenario"], r["seed"]): r for r in X.read(os.path.join(HERE, "experiments.jsonl"))}
    jobs = sorted(rec)
    with mp.Pool(a.workers) as pool:
        rows = []
        for n, r in enumerate(pool.imap_unordered(one, jobs), 1):
            rows.append(r)
            if n % 30 == 0:
                print("  %d of %d" % (n, len(jobs)), flush=True)
    by = {}
    mismatch = []
    for r in rows:
        old = rec[(r["scenario"], r["seed"])]
        if r["S"] != old["pbo"]:
            mismatch.append((r["scenario"], r["seed"], old["pbo"], r["S"]))
        others_ok = all(f == "PBO (CSCV)" for f in old["failed"])          # every other check passed
        r["full_S"] = old["full_pass"]
        r["full_D"] = others_ok and r["D_median"] <= LIMIT
        r["S_pass"], r["D_pass"] = r["S"] <= LIMIT, r["D_median"] <= LIMIT
        by.setdefault(r["scenario"], []).append(r)
    table = {k: {"runs": len(v), "S_pass": sum(r["S_pass"] for r in v), "D_pass": sum(r["D_pass"] for r in v),
                 "full_S": sum(r["full_S"] for r in v), "full_D": sum(r["full_D"] for r in v),
                 "median_S": sorted(r["S"] for r in v)[len(v) // 2], "median_D": sorted(r["D_median"] for r in v)[len(v) // 2]}
             for k, v in sorted(by.items())}
    pool_rate = lambda names, key: round(sum(table[n][key] for n in names) / sum(table[n]["runs"] for n in names), 3)  # noqa: E731
    crit = {
        "A1": {"required": "under D: strong >= 24/30; zero, zero_thin, random_on_zero, random_on_edge <= 3/30 each; loser 0",
               "value": {k: table[k]["full_D"] for k in ("strong", "zero", "zero_thin", "random_on_zero", "random_on_edge", "loser")},
               "pass": table["strong"]["full_D"] >= 24 and all(table[k]["full_D"] <= 3 for k in ("zero", "zero_thin", "random_on_zero", "random_on_edge"))
               and table["loser"]["full_D"] == 0},
        "A2": {"required": "no-edge pooled: D's PBO pass rate <= S's", "value": {"S": pool_rate(NO_EDGE, "S_pass"), "D": pool_rate(NO_EDGE, "D_pass")},
               "pass": pool_rate(NO_EDGE, "D_pass") <= pool_rate(NO_EDGE, "S_pass")},
        "A3": {"required": "edge pooled: D's PBO pass rate >= S's - 0.05", "value": {"S": pool_rate(EDGE, "S_pass"), "D": pool_rate(EDGE, "D_pass")},
               "pass": pool_rate(EDGE, "D_pass") >= pool_rate(EDGE, "S_pass") - 0.05},
        "A4": {"required": "S equals the recorded PBO on all 300 runs", "value": {"mismatches": len(mismatch), "shown": mismatch[:10]},
               "pass": not mismatch},
    }
    adopt = all(c["pass"] for c in crit.values())
    out = {"run_at": dt.datetime.now(dt.timezone.utc).isoformat(), "git": X.git_state(), "criteria": crit, "adopt_D": adopt,
           "scenarios": table, "rows": sorted(rows, key=lambda r: (r["scenario"], r["seed"]))}
    with open(os.path.join(HERE, "pbo_rule_results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    print(json.dumps({"criteria": crit, "adopt_D": adopt, "scenarios": table}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
