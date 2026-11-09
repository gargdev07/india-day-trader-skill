"""Tester validation 4 (PREREGISTRATION_4_survivorship.md): does the tester catch a dataset of survivors?

    python research/tester_validation/run_survivorship.py --study
    python research/tester_validation/run_survivorship.py --real --root ../qdata
    python research/tester_validation/run_survivorship.py --gaps --root ../qdata

--study builds markets where stocks fail, judges the dip buyer on the point-in-time data, on survivors only and on a control,
and writes survivorship_results.json and survivorship_experiments.jsonl beside this file. --real runs the survivorship check on
the real development data for every cash strategy and records it in research/experiments.jsonl; it reports no P&L and moves no
status. --gaps counts trades held through a gap in a stock's EQ-series data and writes eq_gap_results.json; it changes nothing.
"""

import argparse
import bisect
import datetime as dt
import json
import multiprocessing as mp
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import survivorship as SV  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
from india_quant.strategy import registry  # noqa: E402

SEEDS = list(range(3000, 3005))
STOCKS = 160
DISTRESS = 0.0008
GAP_SESSIONS = 10


def markets(seed):
    """-> {scenario: dataset}, plus the point-in-time distress episodes."""
    pit, _, distress = Y.market_dataset(Y.Market(seed=seed, stocks=STOCKS, edge_pct=0.0, distress_prob=DISTRESS), with_distress=True)
    control, _ = Y.market_dataset(Y.Market(seed=seed, stocks=STOCKS, edge_pct=0.0, distress_prob=DISTRESS, fail_prob=0.0))
    return {"point_in_time": pit, "survivors_only": Y.survivors_only(pit), "control": control}, distress


def positions_kept(ds, distress, trades, protocol):
    """V3 on one point-in-time market: no position in a failing stock is lost. -> {checked, problems}."""
    lo, hi, _ = R.D.periods(protocol)["development"]
    s = Y.SynDip()
    by_symbol = {}
    for t in trades:
        by_symbol.setdefault(t["symbol"], []).append(t)
    problems, signals, held_over_gap, data_ended = [], 0, 0, 0
    for sym, eps in distress.items():
        failed = [e for e in eps if e["failed"]]
        if not failed:
            continue
        f = failed[0]["failure"]
        bars = ds.bars[sym]
        mine = sorted(by_symbol.get(sym, []), key=lambda t: t["entry_index"])
        by_signal = {t["signal_date"]: t for t in mine}
        feats = s.prepare(bars, ds.context)
        busy = -1
        for i in range(len(bars) - 1):                 # a signal on the last bar has no next open to buy
            d = bars[i]["d"]
            if not (lo <= d <= hi) or s.signal_at(i, bars, feats, ds.context) is None:
                continue
            signals += 1
            t = by_signal.get(d)
            if t is not None:
                busy = t["exit_index"]
            elif i > busy:
                problems.append({"symbol": sym, "signal_date": str(d), "problem": "a signal the engine could act on has no trade"})
        for t in mine:
            if t["exit_index"] > len(bars) - 1:
                problems.append({"symbol": sym, "entry_date": str(t["entry_date"]), "problem": "exits after the data ends"})
            if t["entry_index"] < f <= t["exit_index"]:
                held_over_gap += 1
                ceiling = max(b["h"] for b in bars[f:t["exit_index"] + 1])
                if t["exit"] > ceiling + 1e-9:
                    problems.append({"symbol": sym, "entry_date": str(t["entry_date"]), "problem": "sold above every price after the gap",
                                     "exit": t["exit"], "highest_after_gap": ceiling})
            data_ended += t["exit_why"] == "data ended"
    return {"failed_stocks": sum(1 for eps in distress.values() if any(e["failed"] for e in eps)), "signals_checked": signals,
            "held_over_failure_gap": held_over_gap, "data_ended_exits": data_ended, "problems": problems}


def judge_one(seed):
    protocol, _ = R.load_protocol()
    dss, distress = markets(seed)
    s = Y.SynDip()
    out = {"seed": seed, "scenarios": {}}
    for name, ds in dss.items():
        trades, st, checks, dev = R.judge_development(s, ds, protocol, look_ahead=False)
        _, numbers, vchecks, val, n = R.judge_validation(s, ds, protocol, Y.DIP_GRID)
        perf = [c for c in checks if c["name"] not in ("no survivorship gap", "costs reconcile", "fills realistic")]
        out["scenarios"][name] = {
            "stocks": len(ds.bars), "ended": len(ds.force_end), "trades": st["trades"], "avg_r_net": st.get("avg_r_net"),
            "profit_factor": st.get("profit_factor"), "survivorship": st["survivorship_check"],
            "flagged": not st["survivorship_check"]["clean"], "development": dev, "validation": val,
            "performance_gates_alone": all(c["pass"] for c in perf) and val == "PASS",
            "failed": [c["name"] for c in checks + vchecks if not c["pass"]], "pbo": numbers["pbo"]["pbo"], "variants": n}
        if name == "point_in_time":
            out["positions"] = positions_kept(ds, distress, trades, protocol)
    out["fingerprint"] = json.dumps({k: v["survivorship"] for k, v in out["scenarios"].items()}, sort_keys=True, default=str)
    return out


def repeat_in_new_process(seed):
    """V4: the survivorship check on one seed, in a fresh interpreter. -> its fingerprint."""
    code = ("import json,sys; sys.path.insert(0, %r); from research.tester_validation import run_survivorship as S; "
            "from india_quant.research import runner as R; p,_=R.load_protocol(); dss,_=S.markets(%d); "
            "lo,hi,_=R.D.periods(p)['development']; "
            "print(json.dumps({k: S.SV.check(d, lo, hi) for k, d in dss.items()}, sort_keys=True, default=str))")
    root = os.path.dirname(os.path.dirname(HERE))
    return subprocess.run([sys.executable, "-c", code % (root, seed)], capture_output=True, text=True, check=True, cwd=root).stdout.strip()


def study(workers):
    with mp.Pool(min(workers, len(SEEDS))) as pool:
        rows = pool.map(judge_one, SEEDS)
    again = repeat_in_new_process(SEEDS[0])
    first = json.dumps({k: v["survivorship"] for k, v in rows[0]["scenarios"].items()}, sort_keys=True, default=str)
    sc = lambda name: [r["scenarios"][name] for r in rows]  # noqa: E731
    v1 = sum(x["flagged"] for x in sc("survivors_only"))
    v2 = sum(x["flagged"] for x in sc("point_in_time") + sc("control"))
    problems = [p for r in rows for p in r["positions"]["problems"]]
    criteria = {
        "V1": {"required": "5 of 5", "value": v1, "pass": v1 == len(SEEDS)},
        "V2": {"required": "0 of 10", "value": v2, "pass": v2 == 0},
        "V3": {"required": "no position in a failing stock lost", "value": {
            "signals_checked": sum(r["positions"]["signals_checked"] for r in rows),
            "held_over_failure_gap": sum(r["positions"]["held_over_failure_gap"] for r in rows),
            "data_ended_exits": sum(r["positions"]["data_ended_exits"] for r in rows), "problems": problems[:20],
            "problems_total": len(problems)}, "pass": not problems},
        "V4": {"required": "identical in a new process", "value": first == again, "pass": first == again},
    }
    trap = {name: {"performance_gates_alone": sum(x["performance_gates_alone"] for x in sc(name)),
                   "avg_r_net": [x["avg_r_net"] for x in sc(name)], "trades": [x["trades"] for x in sc(name)]}
            for name in ("point_in_time", "survivors_only", "control")}
    commit, dirty = X.git_state()
    doc = {"study": "tester validation 4: survivorship", "run_at": dt.datetime.now(dt.timezone.utc).isoformat(), "git_commit": commit,
           "git_dirty": dirty, "seeds": SEEDS, "criteria": criteria, "trap": trap, "rows": rows,
           "note": "V5 (real data) and V6 (earlier validations) are recorded separately: --real, run_study.py, run_lookahead.py"}
    with open(os.path.join(HERE, "survivorship_results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    log = os.path.join(HERE, "survivorship_experiments.jsonl")
    for r in rows:
        X.append("synthetic_validation", "syn_dip@1", json.loads(json.dumps(r, default=str)), path=log, git=(commit, dirty))
    print(json.dumps({"criteria": criteria, "trap": trap, "git_commit": commit, "git_dirty": dirty}, indent=1, default=str))
    return 0


def cash_strategies():
    """-> [strategy instance] for every registered cash-stock strategy, by key."""
    return [registry.REGISTRY[k]() for k in sorted(registry.keys()) if registry.REGISTRY[k]().definition.kind in ("per_stock", "cross_sectional")]


def real(root):
    protocol, psha = R.load_protocol()
    lo, hi, _ = R.D.periods(protocol)["development"]
    clean = 0
    for s in cash_strategies():
        ds = R.dataset(s.definition.kind, root, protocol, "development")
        sv = SV.check(ds, lo, hi)
        clean += sv["clean"]
        X.append("survivorship_check", s.definition.key(), {"fingerprint": s.definition.fingerprint(), "protocol_sha256": psha,
                                                           "data": ds.manifest, "variants": 0,
                                                           "verdict": "CLEAN" if sv["clean"] else "FLAGGED", "survivorship": sv})
        print("  %-28s %s %s" % (s.definition.key(), "CLEAN" if sv["clean"] else "FLAGGED", json.dumps(sv, default=str)), flush=True)
    print("checked %d cash strategies, clean %d" % (len(cash_strategies()), clean))
    return 0


def gaps(root):
    """Trades held across a gap of more than GAP_SESSIONS sessions in a stock's EQ-series bars, per cash strategy, engine as is."""
    protocol, _ = R.load_protocol()
    out = {}
    for s in cash_strategies():
        ds = R.dataset(s.definition.kind, root, protocol, "development")
        cal = ds.calendar        # a stock can trade on a day the index file lacks (2023-11-12, Muhurat): count by position
        trades, st, _, _ = R.judge_development(s, ds, protocol, look_ahead=False)
        hit = []
        for t in trades:
            bars = ds.bars[t["symbol"]]
            held = [b["d"] for b in bars if t["entry_date"] <= b["d"] <= t["exit_date"]]
            widest = max((bisect.bisect_left(cal, b) - bisect.bisect_left(cal, a) for a, b in zip(held, held[1:])), default=1) - 1
            if widest > GAP_SESSIONS:
                hit.append((t["symbol"], str(t["entry_date"]), str(t["exit_date"]), widest, t["r_net"]))
        sum_all = sum(t["r_net"] for t in trades)
        sum_hit = sum(h[4] for h in hit)
        out[s.definition.key()] = {"trades": len(trades), "held_through_gap": len(hit), "r_net_of_those": round(sum_hit, 3),
                                   "avg_r_net": st.get("avg_r_net"),
                                   "avg_r_net_without": round((sum_all - sum_hit) / (len(trades) - len(hit)), 4) if len(trades) > len(hit) else None,
                                   "examples": sorted(hit, key=lambda h: -abs(h[4]))[:5]}
        print("  %-28s %s" % (s.definition.key(), json.dumps({k: v for k, v in out[s.definition.key()].items() if k != "examples"})), flush=True)
    commit, dirty = X.git_state()
    with open(os.path.join(HERE, "eq_gap_results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"measured_at": dt.datetime.now(dt.timezone.utc).isoformat(), "git_commit": commit, "git_dirty": dirty,
                   "gap_sessions_over": GAP_SESSIONS, "period": "development", "strategies": out}, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study", action="store_true")
    ap.add_argument("--real", action="store_true")
    ap.add_argument("--gaps", action="store_true")
    ap.add_argument("--root", default="../qdata")
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args()
    if a.real:
        return real(a.root)
    if a.gaps:
        return gaps(a.root)
    return study(a.workers)


if __name__ == "__main__":
    sys.exit(main())
