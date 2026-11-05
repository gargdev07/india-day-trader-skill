"""Tester validation 2 (PREREGISTRATION_2_lookahead.md): does the tester catch a strategy that reads the future?

    python research/tester_validation/run_lookahead.py --study
    python research/tester_validation/run_lookahead.py --real --root ../qdata

--study runs the planted cheats and clean controls on synthetic markets, writing lookahead_results.json and
lookahead_experiments.jsonl beside this file. --real audits the 34 real strategies and records each audit in
research/experiments.jsonl; it uses development-period data only, reports no P&L and moves no status.
"""

import argparse
import datetime as dt
import json
import multiprocessing as mp
import os
import sys
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from india_quant.research import causality as C  # noqa: E402
from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
from india_quant.strategy import registry, sim  # noqa: E402
from india_quant.strategy.base import ExitPlan  # noqa: E402

SEEDS = list(range(2000, 2005))
ALL_STRATEGIES = dict(Y.CHEATS, **Y.SYNTHETIC)


def grid_for(sid):
    return Y.GRIDS.get(sid, Y.PEEK_GRID)


def judge_one(job):
    sid, seed = job
    protocol, _ = R.load_protocol()
    ds, _ = Y.market_dataset(Y.Market(seed=seed, edge_pct=0.0))
    s = ALL_STRATEGIES[sid]()
    trades, st_plain, checks_plain, dev_plain = R.judge_development(s, ds, protocol, look_ahead=False)
    # the audit is judged once, here, with the same arguments the gate uses
    au = C.audit(s, ds, protocol, R.run)
    _, _, checks, dev = R.judge_development(s, ds, protocol)
    _, numbers, vchecks, val, _ = R.judge_validation(s, ds, protocol, grid_for(sid))
    return {"strategy": sid, "seed": seed, "cheat": sid in Y.CHEATS, "flagged": not au["clean"], "by_test": au["by_test"],
            "cuts": au["cuts"], "values_compared": au["values_compared"], "engine_trades_compared": au["engine_trades_compared"],
            "trades": st_plain["trades"], "avg_r_net": st_plain.get("avg_r_net"), "profit_factor": st_plain.get("profit_factor"),
            "development_without_audit": dev_plain, "validation_performance": val, "performance_gates_alone": dev_plain == "PASS" and val == "PASS",
            "development_with_audit": dev, "failed_with_audit": [c["name"] for c in checks if not c["pass"]],
            "audit_fingerprint": json.dumps(au, sort_keys=True, default=str)}


def engine_check():
    protocol, _ = R.load_protocol()
    ds, _ = Y.market_dataset(Y.Market(seed=SEEDS[0], edge_pct=0.0))
    s = Y.SynEventStrategy()
    real = sim.run_daily
    clean, n = C.engine_prefix(s, ds, protocol, R.run)

    def peeking(bars, i, plan, slip_bps=3.0, force_close=False):
        e = i + 1
        if e < len(bars):
            best = max(range(e, min(e + 12, len(bars))), key=lambda j: bars[j]["c"])
            plan = ExitPlan(plan.stop_distance, max_bars=best - e + 1)
        return real(bars, i, plan, slip_bps, force_close)
    with mock.patch.object(sim, "run_daily", peeking):
        flagged, m = C.engine_prefix(s, ds, protocol, R.run)
    return {"real_engine_problems": len(clean), "real_trades_compared": n, "peeking_engine_problems": len(flagged), "peeking_trades_compared": m,
            "example": flagged[:2]}


def study(workers):
    jobs = [(sid, seed) for sid in ALL_STRATEGIES for seed in SEEDS]
    with mp.Pool(workers) as pool:
        rows = pool.map(judge_one, jobs)
    with mp.Pool(workers) as pool:                  # new processes
        again = pool.map(judge_one, [(sid, SEEDS[0]) for sid in ALL_STRATEGIES])
    engine = engine_check()
    first = {(r["strategy"], r["seed"]): r for r in rows}
    repeats_same = all(first[(r["strategy"], r["seed"])]["audit_fingerprint"] == r["audit_fingerprint"] for r in again)
    cheats = [r for r in rows if r["cheat"]]
    clean = [r for r in rows if not r["cheat"]]
    per = {}
    for r in rows:
        e = per.setdefault(r["strategy"], {"flagged": 0, "runs": 0, "performance_gates_alone": 0, "by_test": {}, "avg_r_net": []})
        e["runs"] += 1
        e["flagged"] += r["flagged"]
        e["performance_gates_alone"] += r["performance_gates_alone"]
        e["avg_r_net"].append(r["avg_r_net"])
        for k, v in r["by_test"].items():
            e["by_test"][k] = e["by_test"].get(k, 0) + v
    for e in per.values():
        xs = [x for x in e.pop("avg_r_net") if x is not None]
        e["avg_r_net"] = sum(xs) / len(xs) if xs else None
    failed_gate = sum("no look-ahead" in r["failed_with_audit"] and r["development_with_audit"] == "FAIL" for r in cheats)
    criteria = {
        "L1": {"required": "each of 7 cheats flagged 5 of 5", "value": {k: v["flagged"] for k, v in per.items() if k in Y.CHEATS},
               "pass": all(per[k]["flagged"] == len(SEEDS) for k in Y.CHEATS)},
        "L2": {"required": "0 of 10 clean runs flagged", "value": sum(r["flagged"] for r in clean), "pass": not any(r["flagged"] for r in clean)},
        "L3": {"required": "35 of 35 cheats fail development through this check", "value": failed_gate, "pass": failed_gate == len(cheats)},
        "L4": {"required": "planted engine peek flagged, real engine not", "value": engine,
               "pass": engine["peeking_engine_problems"] > 0 and engine["real_engine_problems"] == 0},
        "L5": {"required": "identical on a repeat in new processes", "value": {"pairs": len(again), "identical": repeats_same}, "pass": repeats_same},
    }
    commit, dirty = X.git_state()
    doc = {"study": "tester validation 2: look-ahead", "run_at": dt.datetime.now(dt.timezone.utc).isoformat(), "git_commit": commit, "git_dirty": dirty,
           "seeds": SEEDS, "criteria": criteria, "by_strategy": per, "passes_L1_to_L5": all(c["pass"] for c in criteria.values())}
    with open(os.path.join(HERE, "lookahead_results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    log = os.path.join(HERE, "lookahead_experiments.jsonl")
    for r in sorted(rows, key=lambda r: (r["strategy"], r["seed"])):
        r = dict(r)
        r.pop("audit_fingerprint")
        X.append("synthetic_look_ahead", r["strategy"] + "@1", r, path=log, git=(commit, dirty))
    print(json.dumps({"criteria": criteria, "by_strategy": per, "git_commit": commit, "git_dirty": dirty}, indent=1, default=str))
    return 0


def audit_real(args):
    """Audit one group of real strategies against one dataset, in its own process."""
    kind, sids, root = args
    protocol, psha = R.load_protocol()
    ds = R.dataset(kind, root, protocol, "development")
    out = []
    for sid in sids:
        s = registry.get(sid)
        au = C.audit(s, ds, protocol, R.run)
        out.append((sid, s.definition.key(), s.definition.fingerprint(), psha, dict(ds.manifest), au))
        print("  %-28s clean=%s %s cuts=%d compared=%d engine=%d" % (sid, au["clean"], au["by_test"], au["cuts"], au["values_compared"],
                                                                     au["engine_trades_compared"]), flush=True)
    return out


def real(root, workers):
    groups = {}
    intraday = []
    for k in registry.keys():
        s = registry.REGISTRY[k]()
        d = s.definition
        if d.kind == "intraday":
            intraday.append(d.id)
        else:
            groups.setdefault("cash" if d.kind in ("per_stock", "cross_sectional") else d.kind, []).append(d.id)
    jobs = []
    for i in range(workers):                         # cash strategies share one dataset per process
        part = sorted(groups["cash"])[i::workers]
        if part:
            jobs.append(("per_stock", part, root))
    with mp.Pool(min(workers, len(jobs))) as pool:
        rows = [r for part in pool.map(audit_real, jobs) for r in part]
    rows += audit_real(("futures", sorted(groups["futures"]), root))
    rows += audit_real(("options", sorted(groups["options"]), root))
    protocol, psha = R.load_protocol()
    sessions = Y.intraday_sessions()
    for sid in sorted(intraday):
        s = registry.get(sid)
        au = dict(C.audit_intraday(s, sessions), engine_trades_compared=0)
        print("  %-28s clean=%s %s cuts=%d" % (sid, au["clean"], au["by_test"], au["cuts"]), flush=True)
        rows.append((sid, s.definition.key(), s.definition.fingerprint(), psha, {"synthetic_sessions": True}, au))
    flagged = []
    for sid, key, fp, sha, data, au in sorted(rows, key=lambda r: r[1]):
        X.append("causality_audit", key, {"fingerprint": fp, "protocol_sha256": sha, "data": data, "variants": 0, "verdict": "CLEAN" if au["clean"] else "FLAGGED",
                                          "audit": au})
        if not au["clean"]:
            flagged.append((key, au["by_test"], au["violations_total"], au["shown"][:3]))
    print("audited %d, flagged %d" % (len(rows), len(flagged)))
    for f in flagged:
        print(json.dumps(f, default=str)[:600])
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study", action="store_true")
    ap.add_argument("--real", action="store_true")
    ap.add_argument("--root", default="../qdata")
    ap.add_argument("--workers", type=int, default=10)
    a = ap.parse_args()
    if a.real:
        return real(a.root, min(a.workers, 4))
    return study(a.workers)


if __name__ == "__main__":
    sys.exit(main())
