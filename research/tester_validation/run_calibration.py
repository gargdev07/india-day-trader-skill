"""Tester validation 10 (PREREGISTRATION_10_gate_calibration.md beside this file): the real gates on planted edges of a
known Sharpe ratio; a pilot maps edge to Sharpe first. Fix plan B8.

    python research/tester_validation/run_calibration.py [--workers 10]

Writes calibration_pilot.json, calibration_runs.jsonl and calibration_results.json beside this file, and
research/GATE_CALIBRATION.md. It never touches research/experiments.jsonl, the strategy registry or any real dataset.
"""

import argparse
import datetime as dt
import json
import math
import multiprocessing as mp
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)

from india_quant.research import data as D  # noqa: E402
from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import stats as S  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402

PILOT_EDGES = (0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.6)
PILOT_SEEDS = range(3000, 3020)
TARGETS = (0.5, 0.8, 1.0, 1.5)
SEEDS = range(2000, 2200)
RANDOM_SEEDS = range(2000, 2100)
EVENT_PROB = 0.01
V_SR = 0.07101                          # fixed in the preregistration, from the real record (monthly units)
N_TRIALS = {"N265": 265, "N44": 44, "N35": 35}
DSR_MIN = 0.95


def _period():
    protocol, _ = R.load_protocol()
    lo, hi, _ = D.periods(protocol)["development"]
    return protocol, lo, hi


def annual_sharpe(trades, lo, hi):
    ys = S.monthly_r(trades, lo, hi)
    m = sum(ys) / len(ys)
    sd = math.sqrt(sum((y - m) ** 2 for y in ys) / (len(ys) - 1))
    return (m / sd * math.sqrt(12)) if sd else 0.0


def pilot_one(job):
    edge, seed = job
    protocol, lo, hi = _period()
    ds, _ = Y.market_dataset(Y.Market(seed=seed, edge_pct=edge, event_prob=EVENT_PROB))
    trades = R.run(Y.SYNTHETIC["syn_event"](), ds, protocol)
    return {"edge": edge, "seed": seed, "sharpe": annual_sharpe(trades, lo, hi), "trades": len(trades)}


def edges_for(pilot):
    by = {}
    for r in pilot:
        by.setdefault(r["edge"], []).append(r["sharpe"])
    pts = sorted((e, sum(v) / len(v)) for e, v in by.items())
    out = {}
    for t in TARGETS:
        hit = None
        for (e0, s0), (e1, s1) in zip(pts, pts[1:]):
            if s0 <= t <= s1 and s1 > s0:
                hit = e0 + (t - s0) * (e1 - e0) / (s1 - s0)
                break
        out[t] = None if hit is None else round(hit, 4)
    return out, pts


def judge_one(job):
    level, sid, edge, seed = job
    protocol, lo, hi = _period()
    ds, _ = Y.market_dataset(Y.Market(seed=seed, edge_pct=edge, event_prob=EVENT_PROB))
    s = Y.SYNTHETIC[sid]()
    trades, st, dev_checks, dev = R.judge_development(s, ds, protocol)
    base, numbers, val_checks, val, n = R.judge_validation(s, ds, protocol, Y.GRIDS[sid])
    ys = S.monthly_r(trades, lo, hi)
    return {"level": level, "strategy": sid, "edge": edge, "seed": seed, "trades": st["trades"],
            "avg_r_net": st.get("avg_r_net"), "development": dev, "validation": val,
            "checks": {c["name"]: bool(c["pass"]) for c in dev_checks + val_checks},
            "pbo": numbers["pbo"]["pbo"], "variants_avg_r_net": numbers["sensitivity"], "monthly": ys,
            "sharpe": annual_sharpe(trades, lo, hi), "fingerprint": Y.trades_fingerprint(trades)}


def dsr(run, n):
    return S.deflated_sharpe(run["monthly"], n, V_SR)["dsr"]


def stacks(run):
    """The preregistered candidate stacks on one recorded run. -> {stack: pass}."""
    allc = all(run["checks"].values())
    nopbo = all(v for k, v in run["checks"].items() if k != "PBO (CSCV)")
    d = {k: (dsr(run, n) or 0) >= DSR_MIN for k, n in N_TRIALS.items()}
    return {"S0": allc, "S1": nopbo, "S2": nopbo and d["N265"], "S3": nopbo and d["N44"], "S4": nopbo and d["N35"],
            "S5": allc and d["N44"]}


def evaluate(runs):
    levels = {}
    for r in runs:
        levels.setdefault(r["level"], []).append(r)
    table = {}
    for lvl, rs in levels.items():
        n = len(rs)
        st = [stacks(r) for r in rs]
        fails = {}
        for r in rs:
            for k, v in r["checks"].items():
                if not v:
                    fails[k] = fails.get(k, 0) + 1
        pbos = sorted(r["pbo"] for r in rs if r["pbo"] is not None)
        allpos = sum(1 for r in rs if all((v or 0) > 0 for v in r["variants_avg_r_net"].values()))
        table[lvl] = {"runs": n, "edge": rs[0]["edge"], "strategy": rs[0]["strategy"],
                      "mean_sharpe": round(sum(r["sharpe"] for r in rs) / n, 3),
                      "pass_rate": {k: round(sum(s[k] for s in st) / n, 4) for k in st[0]},
                      "failed_checks": dict(sorted(fails.items(), key=lambda kv: -kv[1])),
                      "pbo_median": pbos[len(pbos) // 2] if pbos else None,
                      "pbo_share_le_030": round(sum(p <= 0.30 for p in pbos) / len(pbos), 3) if pbos else None,
                      "all_variants_positive_share": round(allpos / n, 3),
                      "dsr_median": {k: sorted(dsr(r, nn) or 0 for r in rs)[n // 2] for k, nn in N_TRIALS.items()}}
    return table


def propose(table):
    noise = [k for k in ("sharpe_0", "random_on_1.0", "random_on_0") if k in table]
    out = {}
    for sk in ("S0", "S1", "S2", "S3", "S4", "S5"):
        fp = max(table[k]["pass_rate"][sk] for k in noise)
        p10 = table.get("sharpe_1.0", {}).get("pass_rate", {}).get(sk)
        p08 = table.get("sharpe_0.8", {}).get("pass_rate", {}).get(sk)
        out[sk] = {"false_positive": fp, "power_1.0": p10, "power_0.8": p08,
                   "qualifies": p10 is not None and fp <= 0.05 and p10 >= 0.60}
    q = [k for k, v in out.items() if v["qualifies"]]
    order = {"S2": 265, "S3": 44, "S4": 35, "S5": 44, "S0": 0, "S1": 0}
    q.sort(key=lambda k: (out[k]["false_positive"], -(out[k]["power_0.8"] or 0), -order[k]))
    return out, (q[0] if q else None)


def render(table, pilot_pts, edges, choice, stacks_out, meta):
    L = ["# Gate calibration (fix plan B8)", "",
         "Generated by `python research/tester_validation/run_calibration.py` at commit `%s` on %s, as preregistered in "
         "`research/tester_validation/PREREGISTRATION_10_gate_calibration.md`. Synthetic markets with a planted edge of "
         "known size; the real gates (protocol v21). **This measures the gates; it moves no strategy.**"
         % (meta["git_commit"], meta["at"][:10]), "",
         "## Edge to Sharpe (pilot, 20 seeds each)", "", "| edge_pct | mean annual Sharpe (net, monthly series) |",
         "| --- | --- |"]
    L += ["| %s | %.3f |" % (e, s) for e, s in pilot_pts]
    L += ["", "Edge used for each target Sharpe: " + ", ".join("%s -> %s" % (t, e) for t, e in edges.items()), "",
          "## Pass rates", "",
          "| case | runs | mean Sharpe | S0 (v21) | S1 (no PBO) | S2 (DSR N=265) | S3 (DSR N=44) | S4 (DSR N=35) | S5 (v21 + DSR N=44) | "
          "PBO median | PBO <= 0.30 | all variants positive |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for k in sorted(table, key=lambda k: (not k.startswith("sharpe"), k)):
        t = table[k]
        p = t["pass_rate"]
        L.append("| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            k, t["runs"], t["mean_sharpe"], p["S0"], p["S1"], p["S2"], p["S3"], p["S4"], p["S5"], t["pbo_median"],
            t["pbo_share_le_030"], t["all_variants_positive_share"]))
    L += ["", "## Which check decides", ""]
    for k in sorted(table):
        L.append("* **%s**: %s" % (k, ", ".join("%s %d" % kv for kv in list(table[k]["failed_checks"].items())[:6]) or "none"))
    L += ["", "## The preregistered rule", "", "| stack | false positive (worst noise case) | pass at Sharpe 1.0 | "
          "pass at Sharpe 0.8 | qualifies (<= 5 %, >= 60 %) |", "| --- | --- | --- | --- | --- |"]
    for k, v in stacks_out.items():
        L.append("| %s | %s | %s | %s | %s |" % (k, v["false_positive"], v["power_1.0"], v["power_0.8"], v["qualifies"]))
    L += ["", "**Proposed for v22: %s.**" % (choice or "nothing qualifies; v21 stays"), ""]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--allow-dirty", action="store_true", help="tests only")
    a = ap.parse_args()
    commit, dirty = X.git_state()
    if dirty and not a.allow_dirty:
        raise SystemExit("the tree is dirty: the calibration runs from a committed clean tree")
    t0 = dt.datetime.now(dt.timezone.utc)
    with mp.Pool(a.workers) as pool:
        pilot = pool.map(pilot_one, [(e, s) for e in PILOT_EDGES for s in PILOT_SEEDS])
    edges, pts = edges_for(pilot)
    with open(os.path.join(HERE, "calibration_pilot.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"edges": {str(k): v for k, v in edges.items()}, "points": pts, "runs": pilot}, fh, indent=1)
    print("pilot: %s" % edges, flush=True)
    jobs = [("sharpe_0", "syn_event", 0.0, s) for s in SEEDS]
    for t, e in edges.items():
        if e is not None:
            jobs += [("sharpe_%s" % t, "syn_event", e, s) for s in SEEDS]
    if edges.get(1.0) is not None:
        jobs += [("random_on_1.0", "syn_random", edges[1.0], s) for s in RANDOM_SEEDS]
    jobs += [("random_on_0", "syn_random", 0.0, s) for s in RANDOM_SEEDS]
    runs = []
    out = os.path.join(HERE, "calibration_runs.jsonl")
    with open(out, "w", encoding="utf-8", newline="\n") as fh, mp.Pool(a.workers) as pool:
        for n, r in enumerate(pool.imap_unordered(judge_one, jobs), 1):
            runs.append(r)
            fh.write(json.dumps(r, default=str) + "\n")
            fh.flush()
            if n % 50 == 0:
                print("  %d of %d" % (n, len(jobs)), flush=True)
    table = evaluate(runs)
    so, choice = propose(table)
    meta = {"git_commit": commit, "git_dirty": dirty, "at": t0.isoformat(),
            "finished": dt.datetime.now(dt.timezone.utc).isoformat(), "v_sr": V_SR, "n_trials": N_TRIALS}
    with open(os.path.join(HERE, "calibration_results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"meta": meta, "edges": {str(k): v for k, v in edges.items()}, "table": table, "stacks": so,
                   "proposed": choice}, fh, indent=1, default=str)
    with open(os.path.join(REPO, "research", "GATE_CALIBRATION.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render(table, pts, edges, choice, so, meta))
    print("proposed: %s" % choice)
    return 0


if __name__ == "__main__":
    sys.exit(main())
