"""Tester validation 1 (PREREGISTRATION.md beside this file): the real gates on markets with a known truth.

    python research/tester_validation/run_study.py [--workers 10]
    python research/tester_validation/run_study.py --check-refactor --root ../qdata

Writes results.json and its own hash-chained experiments.jsonl beside this file. It never touches
research/experiments.jsonl, the strategy registry or any real dataset.
--check-refactor instead re-judges a few real strategies, development period only, and compares every
check and trade with the recorded runs: it proves that moving the gates into judge_* changed nothing.
"""

import argparse
import csv
import datetime as dt
import gzip
import json
import math
import multiprocessing as mp
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import stats as S  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402

SEEDS = list(range(1000, 1030))
SCENARIOS = {
    "strong": ("syn_event", 1.2, 0.01),
    "medium": ("syn_event", 0.6, 0.01),
    "weak": ("syn_event", 0.2, 0.01),
    "strong_thin": ("syn_event", 1.2, 0.002),
    "medium_thin": ("syn_event", 0.6, 0.002),
    "zero": ("syn_event", 0.0, 0.01),
    "zero_thin": ("syn_event", 0.0, 0.002),
    "loser": ("syn_event", -1.2, 0.01),
    "random_on_edge": ("syn_random", 1.2, 0.01),
    "random_on_zero": ("syn_random", 0.0, 0.01),
}


def judge_one(job):
    """One scenario on one seed, both gates. Runs in its own process."""
    name, seed = job
    sid, edge, prob = SCENARIOS[name]
    protocol, _ = R.load_protocol()
    ds, _events = Y.market_dataset(Y.Market(seed=seed, edge_pct=edge, event_prob=prob))
    s = Y.SYNTHETIC[sid]()
    trades, st, dev_checks, dev = R.judge_development(s, ds, protocol)
    base, numbers, val_checks, val, n = R.judge_validation(s, ds, protocol, Y.GRIDS[sid])
    # the risk in percent of price, and gross R with slippage taken back out: what T5 and T6 are measured on
    risk_pct = S.mean([100.0 * t["risk"] / t["entry"] for t in trades]) if trades else None
    slip_r = S.mean([2 * 3e-4 * t["entry"] / t["risk"] for t in trades]) if trades else None
    return {"scenario": name, "seed": seed, "strategy": sid, "edge_pct": edge, "event_prob": prob, "trades": st["trades"],
            "avg_r": st.get("avg_r"), "avg_r_net": st.get("avg_r_net"), "profit_factor": st.get("profit_factor"),
            "risk_pct": risk_pct, "slippage_r": slip_r, "development": dev, "validation": val,
            "full_pass": dev == "PASS" and val == "PASS", "failed": [c["name"] for c in dev_checks + val_checks if not c["pass"]],
            "pbo": numbers["pbo"]["pbo"], "bootstrap_lower": numbers["bootstrap"]["lower"],
            "fingerprint": Y.trades_fingerprint(trades), "variants": n}


def pooled(rows, field):
    xs = [r[field] for r in rows if r[field] is not None]
    m = sum(xs) / len(xs)
    se = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs)) if len(xs) > 1 else None
    return m, se


def evaluate(rows, repeats):
    by = {}
    for r in rows:
        by.setdefault(r["scenario"], []).append(r)
    passes = {k: sum(r["full_pass"] for r in v) for k, v in by.items()}
    n = len(SEEDS)
    out = {"T1": {"required": ">= 24 of 30", "value": passes["strong"], "pass": passes["strong"] >= 24}}
    noise = {k: passes[k] for k in ("zero", "zero_thin", "random_on_zero", "random_on_edge")}
    out["T2"] = {"required": "<= 3 of 30 each", "value": noise, "pass": all(v <= 3 for v in noise.values())}
    worst = max(r["avg_r_net"] for r in by["loser"])
    out["T3"] = {"required": "0 of 30, avg net R < 0 on every seed", "value": {"passes": passes["loser"], "highest_avg_r_net": worst},
                 "pass": passes["loser"] == 0 and worst < 0}
    same = all(a["fingerprint"] == b["fingerprint"] and a["development"] == b["development"] and a["validation"] == b["validation"]
               for a, b in repeats)
    out["T4"] = {"required": "identical on a repeat", "value": {"pairs": len(repeats), "identical": same}, "pass": same}
    m, se = pooled(by["zero"], "avg_r")
    slip, _ = pooled(by["zero"], "slippage_r")
    gap = m + slip
    out["T5"] = {"required": "|gross R + slippage| <= max(0.01, 2 SE)", "value": {"gross_r": m, "se": se, "slippage_only_r": -slip, "gap": gap},
                 "pass": abs(gap) <= max(0.01, 2 * se)}
    ms, _ = pooled(by["strong"], "avg_r")
    risk, _ = pooled(by["strong"], "risk_pct")
    planted = 1.2 / risk
    share = (ms - m) / planted
    out["T6"] = {"required": "60 % to 110 %", "value": {"gross_strong": ms, "gross_zero": m, "planted_r": planted, "captured_share": share},
                 "pass": 0.6 <= share <= 1.1}
    table = {}
    for k, v in by.items():
        fails = {}
        for r in v:
            for f in r["failed"]:
                fails[f] = fails.get(f, 0) + 1
        table[k] = {"seeds": len(v), "full_pass": passes[k], "development_pass": sum(r["development"] == "PASS" for r in v),
                    "validation_pass": sum(r["validation"] == "PASS" for r in v), "avg_trades": pooled(v, "trades")[0],
                    "avg_r": pooled(v, "avg_r")[0], "avg_r_net": pooled(v, "avg_r_net")[0], "avg_pbo": pooled(v, "pbo")[0],
                    "avg_bootstrap_lower": pooled(v, "bootstrap_lower")[0], "failed_checks": dict(sorted(fails.items(), key=lambda x: -x[1]))}
    assert all(len(v) == n for v in by.values())
    return out, table


def study(workers):
    jobs = [(k, s) for k in SCENARIOS for s in SEEDS]
    repeats = [(k, SEEDS[0]) for k in SCENARIOS]
    with mp.Pool(workers) as pool:
        rows = []
        for n, r in enumerate(pool.imap_unordered(judge_one, jobs), 1):
            rows.append(r)
            if n % 30 == 0:
                print("  %d of %d" % (n, len(jobs)), flush=True)
    with mp.Pool(workers) as pool:                 # a new pool: new processes for the repeat
        again = pool.map(judge_one, repeats)
    first = {(r["scenario"], r["seed"]): r for r in rows}
    pairs = [(first[(r["scenario"], r["seed"])], r) for r in again]
    criteria, table = evaluate(rows, pairs)
    commit, dirty = X.git_state()
    doc = {"study": "tester validation 1", "run_at": dt.datetime.now(dt.timezone.utc).isoformat(), "git_commit": commit, "git_dirty": dirty,
           "seeds": SEEDS, "criteria": criteria, "scenarios": table, "tester_passes_all": all(c["pass"] for c in criteria.values())}
    with open(os.path.join(HERE, "results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    log = os.path.join(HERE, "experiments.jsonl")
    for r in sorted(rows, key=lambda r: (r["scenario"], r["seed"])):
        X.append("synthetic_validation", r["strategy"] + "@1", dict(r), path=log, git=(commit, dirty))
    print(json.dumps({"criteria": criteria, "git_commit": commit, "git_dirty": dirty}, indent=1, default=str))
    return 0


def _recorded_rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def check_refactor(root):
    """The real gates after the refactor against the records made before it. Development period only."""
    recs = X.read()
    protocol, _ = R.load_protocol()
    bad, compared = [], 0

    def latest(key, kind):
        return [r for r in recs if r["strategy"] == key and r["kind"] == kind][-1]

    def same_trades(key, kind, trades):
        rec = _recorded_rows(latest(key, kind)["trades_file"])
        a = sorted((t["symbol"], t["signal_date"], t["exit_date"], t["r_net"]) for t in rec)
        b = sorted((t["symbol"], str(t["signal_date"]), str(t["exit_date"]), str(t["r_net"])) for t in trades)
        return [(x[0], x[1], x[2], float(x[3])) for x in a] == [(x[0], x[1], x[2], float(x[3])) for x in b]

    for sid, with_validation in (("trend_pullback", True), ("fut_turn_of_month", True), ("opt_bull_put_spread", True), ("momentum_12_1", False)):
        s = R.registry.get(sid)
        key = s.definition.key()
        kind = s.definition.kind
        ds = R.dataset(kind, root, protocol, "development")
        trades, st, checks, verdict = R.judge_development(s, ds, protocol)
        rec = latest(key, "revision_development")
        ok = (verdict == rec["verdict"] and [c for c in checks if c["name"] not in ("no look-ahead", "no survivorship gap", "costs reconcile", "fills realistic")] == rec["checks"] and
              st["avg_r_net"] == rec["metrics"]["avg_r_net"] and
              same_trades(key, "revision_development", trades))
        compared += len(trades)
        print("%-24s development: %s, %d trades, avg %s: %s" % (key, verdict, len(trades), st["avg_r_net"], "same" if ok else "DIFFERENT"))
        bad += [] if ok else [key + " development"]
        if with_validation:
            base, numbers, vchecks, vverdict, n = R.judge_validation(s, ds, protocol, R.section(kind, protocol)[1].get(sid))
            vrec = latest(key, "revision_validation")
            ok = vverdict == vrec["verdict"] and n == vrec["variants"] and vchecks == json.loads(json.dumps(vrec["checks"]))
            print("%-24s validation:  %s, PBO %s: %s" % (key, vverdict, numbers["pbo"]["pbo"], "same" if ok else "DIFFERENT"))
            bad += [] if ok else [key + " validation"]
    print("REFACTOR CHANGED NOTHING (%d trades compared)" % compared if not bad else "DIFFERENCES: %s" % bad)
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--check-refactor", action="store_true")
    ap.add_argument("--root", default="../qdata")
    a = ap.parse_args()
    return check_refactor(a.root) if a.check_refactor else study(a.workers)


if __name__ == "__main__":
    sys.exit(main())
