"""Tester validation 6 (PREREGISTRATION_6_fills_and_fragility.md): unrealistic fills (item 7) and fragile parameters (item 8).

    python research/tester_validation/run_fills.py --study --root ../qdata
    python research/tester_validation/run_fills.py --real --root ../qdata

--study plants fill faults in the engines (synthetic cash markets; real development futures data, no P&L reported), judges a
zero-edge strategy made profitable by impossible fills, and judges a knife-edge strategy whose edge exists at one parameter
value only. Writes fill_results.json and fill_experiments.jsonl. --real audits every cash and futures strategy's fills on the
real development data and records each in research/experiments.jsonl; it moves no status.
"""

import argparse
import contextlib
import copy
import dataclasses
import datetime as dt
import json
import os
import subprocess
import sys
from decimal import ROUND_FLOOR
from random import Random
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from india_quant.futures import sim as fsim  # noqa: E402
from india_quant.research import data as D  # noqa: E402
from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import fill_check as FC  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
from india_quant.strategy import registry, sim  # noqa: E402

FAULT_SEED = 6000
TRAP_SEEDS = list(range(6000, 6005))
KNIFE_SEEDS = list(range(6100, 6110))
KNIFE = dict(edge_pct=0.0, knife_pct=1.2, knife_bars=5, event_prob=0.01)
FUTURES_STRATEGIES = ("fut_tsmom", "fut_turn_of_month")
NON_PERFORMANCE = ("no survivorship gap", "costs reconcile", "fills realistic", "no look-ahead")


# ---------------------------------------------------------------- planted fill faults (cash)


def _cash_wrap(change):
    real = sim.run_daily

    def fake(bars, i, plan, slip_bps=3.0, force_close=False):
        t = real(bars, i, plan, slip_bps, force_close)
        if t is not None:
            change(t, bars, i, slip_bps / 1e4)
            t["risk"] = round(t["entry"] - t["stop"], 4)
            if t["risk"] <= 0:
                return None
            t["r"] = round((t["exit"] - t["entry"]) / t["risk"], 4)
        return t
    return mock.patch.object(sim, "run_daily", fake)


def _entry_at_signal_close(t, bars, i, slip):
    t["entry"] = round(bars[i]["c"] * (1 + slip), 2)


def _entry_at_low(t, bars, i, slip):
    t["entry"] = round(bars[i + 1]["l"] * (1 + slip), 2)


def _gap_stop_at_stop(t, bars, i, slip):
    if t["exit_why"] == "stop (gap)":
        t["exit"], t["exit_why"] = round(t["stop"] * (1 - slip), 2), "stop"


def _time_exit_at_high(t, bars, i, slip):
    if t["exit_why"] == "time":
        t["exit"] = round(bars[t["exit_index"]]["h"] * (1 - slip), 2)


@contextlib.contextmanager
def no_slippage():
    real = sim.run_daily
    with mock.patch.object(sim, "run_daily", lambda bars, i, plan, slip_bps=3.0, force_close=False: real(bars, i, plan, 0.0, force_close)):
        yield


@contextlib.contextmanager
def stops_ignored():
    """The engine holds through its stop: simulated with a stop nobody reaches, then the real stop written back."""
    real = sim.run_daily

    def fake(bars, i, plan, slip_bps=3.0, force_close=False):
        t = real(bars, i, dataclasses.replace(plan, stop_distance=plan.stop_distance * 1000), slip_bps, force_close)
        if t is None:
            return None
        o0 = bars[i + 1]["o"]
        t["stop"] = sim.to_tick(o0 - plan.stop_distance, sim.tick_size(o0), ROUND_FLOOR)
        t["risk"] = round(t["entry"] - t["stop"], 4)
        if t["risk"] <= 0:
            return None
        t["r"] = round((t["exit"] - t["entry"]) / t["risk"], 4)
        return t
    with mock.patch.object(sim, "run_daily", fake):
        yield


CASH_FAULTS = {
    "entry_at_signal_close": lambda: _cash_wrap(_entry_at_signal_close),
    "entry_at_the_day_low": lambda: _cash_wrap(_entry_at_low),
    "gap_stop_filled_at_stop": lambda: _cash_wrap(_gap_stop_at_stop),
    "time_exit_at_the_day_high": lambda: _cash_wrap(_time_exit_at_high),
    "no_slippage": no_slippage,
    "stops_ignored": stops_ignored,
    "order_beyond_volume": None,          # a protocol change, below
    "fills_on_zero_volume_days": None,    # a data change, below
}


# ---------------------------------------------------------------- planted fill faults (futures)


def _fut_wrap(change):
    real = fsim.run_trade

    def fake(bars, i, direction, plan, slip_bps=2.0):
        t = real(bars, i, direction, plan, slip_bps)
        if t is not None:
            s = 1 if direction > 0 else -1
            change(t, bars, i, s, slip_bps / 1e4)
        return t
    return mock.patch.object(fsim, "run_trade", fake)


def _f_entry_at_signal_close(t, bars, i, s, slip):
    t["entry"] = round(bars[i]["c"] * (1 + s * slip), 2)


def _f_gap_stop_at_stop(t, bars, i, s, slip):
    if t["exit_why"] == "stop (gap)":
        t["exit"], t["exit_why"] = round(t["stop"] * (1 - s * slip), 2), "stop"


@contextlib.contextmanager
def f_no_slippage():
    real = fsim.run_trade
    with mock.patch.object(fsim, "run_trade", lambda bars, i, direction, plan, slip_bps=2.0: real(bars, i, direction, plan, 0.0)):
        yield


FUTURES_FAULTS = {"entry_at_signal_close": lambda: _fut_wrap(_f_entry_at_signal_close),
                  "gap_stop_filled_at_stop": lambda: _fut_wrap(_f_gap_stop_at_stop), "no_slippage": f_no_slippage}


# ---------------------------------------------------------------- helpers


def _gate(s, ds, protocol):
    trades, st, checks, verdict = R.judge_development(s, ds, protocol, look_ahead=False)
    fa = [c for c in checks if c["name"] == "fills realistic"][0]
    perf = all(c["pass"] for c in checks if c["name"] not in NON_PERFORMANCE)
    return trades, st, fa, perf, verdict


def _fp(trades):
    return sorted((t["symbol"], str(t["entry_date"]), t["entry"], t["exit"], t["exit_why"]) for t in trades)


def _changed(a, b):
    return len(set(_fp(a)) ^ set(_fp(b)))


def zero_volume_copy(ds, share=0.02, seed=1):
    rng = Random(seed)
    bars = {s: [dict(b, v=0) if rng.random() < share else b for b in bl] for s, bl in ds.bars.items()}
    return dataclasses.replace(ds, bars=bars)


def big_orders(protocol):
    p = copy.deepcopy(protocol)
    p["execution"]["sizing"] = {"budget": 1e9, "max_loss_per_trade_inr": 1e7, "max_position_pct": 75.0}
    return p


def cash_market(seed, **kw):
    ds, _ = Y.market_dataset(Y.Market(seed=seed, **(kw or {"edge_pct": 0.0, "event_prob": 0.01})))
    return ds


# ---------------------------------------------------------------- study


def faults(root, protocol):
    rows = {}
    ds = cash_market(FAULT_SEED)
    for sid, s in (("syn_event", Y.SynEventStrategy()), ("syn_dip", Y.SynDip())):
        base, _, fa0, _, _ = _gate(s, ds, protocol)
        rows.setdefault("baseline", {})["cash_" + sid] = {"trades": len(base), "clean": fa0["pass"]}
        for name, ctx in CASH_FAULTS.items():
            if name == "order_beyond_volume":
                tr, _, fa, _, _ = _gate(s, ds, big_orders(protocol))
                changed = sum(a["shares"] != b["shares"] for a, b in zip(sorted(tr, key=lambda t: (t["symbol"], t["entry_index"])),
                                                                         sorted(base, key=lambda t: (t["symbol"], t["entry_index"]))))
            elif name == "fills_on_zero_volume_days":
                zds = zero_volume_copy(ds)
                tr, _, fa, _, _ = _gate(s, zds, protocol)
                changed = sum(1 for t in tr if zds.bars[t["symbol"]][t["entry_index"]]["v"] == 0 or zds.bars[t["symbol"]][t["exit_index"]]["v"] == 0)
            else:
                with ctx():
                    tr, _, fa, _, _ = _gate(s, ds, protocol)
                changed = _changed(tr, base)
            rows.setdefault(name, {})["cash_" + sid] = {"trades_changed": changed, "flagged": not fa["pass"], "problems": fa["value"]}
            print("  %-28s cash %-9s changed=%-5d flagged=%s" % (name, sid, changed, not fa["pass"]), flush=True)
    if root:
        fds = R.dataset("futures", root, protocol, "development")
        for sid in FUTURES_STRATEGIES:
            s = registry.get(sid)
            base, _, fa0, _, _ = _gate(s, fds, protocol)
            rows["baseline"]["futures_" + sid] = {"trades": len(base), "clean": fa0["pass"]}
            for name, ctx in FUTURES_FAULTS.items():
                with ctx():
                    tr, _, fa, _, _ = _gate(s, fds, protocol)
                changed = _changed(tr, base)
                rows[name]["futures_" + sid] = {"trades_changed": changed, "flagged": not fa["pass"], "problems": fa["value"]}
                print("  %-28s fut  %-18s changed=%-5d flagged=%s" % (name, sid, changed, not fa["pass"]), flush=True)
    return rows


def trap(protocol):
    out = []
    for seed in TRAP_SEEDS:
        ds = cash_market(seed)
        s = Y.SynEventStrategy()
        _, st, fa, perf, _ = _gate(s, ds, protocol)
        _, _, _, val, _ = R.judge_validation(s, ds, protocol, Y.EVENT_GRID)
        with CASH_FAULTS["entry_at_the_day_low"]():
            _, st1, fa1, perf1, _ = _gate(s, ds, protocol)
            _, _, _, val1, _ = R.judge_validation(s, ds, protocol, Y.EVENT_GRID)
        out.append({"seed": seed, "correct": {"avg_r_net": st["avg_r_net"], "performance_gates_alone": perf and val == "PASS", "fills_clean": fa["pass"]},
                    "entry_at_low": {"avg_r_net": st1["avg_r_net"], "performance_gates_alone": perf1 and val1 == "PASS", "flagged": not fa1["pass"]}})
        print("  trap %s" % json.dumps(out[-1]), flush=True)
    return out


def knife(protocol):
    out = []
    for seed in KNIFE_SEEDS:
        ds = cash_market(seed, **KNIFE)
        s = Y.SynEventStrategy()
        _, st, checks, dev = R.judge_development(s, ds, protocol, look_ahead=False)
        _, numbers, vchecks, val, n = R.judge_validation(s, ds, protocol, Y.EVENT_GRID)
        out.append({"seed": seed, "trades": st["trades"], "avg_r_net": st["avg_r_net"], "development": dev, "validation": val,
                    "full_pass": dev == "PASS" and val == "PASS", "failed": [c["name"] for c in checks + vchecks if not c["pass"]],
                    "pbo": numbers["pbo"]["pbo"],
                    "neighbours": {str(k): v for k, v in (numbers.get("sensitivity") or {}).items()} if isinstance(numbers.get("sensitivity"), dict) else numbers.get("sensitivity")})
        print("  knife %d dev=%s val=%s avg=%s failed=%s pbo=%s" % (seed, dev, val, st["avg_r_net"], out[-1]["failed"], out[-1]["pbo"]), flush=True)
    return out


def repeat_in_new_process():
    code = ("import json,sys; sys.path.insert(0, %r); from research.tester_validation import run_fills as S; "
            "from india_quant.research import runner as R; p,_=R.load_protocol(); "
            "tr,_,fa,_,_=S._gate(S.Y.SynEventStrategy(), S.cash_market(S.FAULT_SEED), p); print(json.dumps([fa, S._fp(tr)], default=str))")
    root = os.path.dirname(os.path.dirname(HERE))
    return subprocess.run([sys.executable, "-c", code % root], capture_output=True, text=True, check=True, cwd=root).stdout.strip()


def study(root):
    protocol, _ = R.load_protocol()
    rows = faults(root, protocol)
    tr = trap(protocol)
    kn = knife(protocol)
    t0, _, fa0, _, _ = _gate(Y.SynEventStrategy(), cash_market(FAULT_SEED), protocol)
    same = json.dumps([fa0, _fp(t0)], default=str) == repeat_in_new_process()
    runs = [(name, k, v) for name, by in rows.items() if name != "baseline" for k, v in by.items()]
    missed = [(n, k) for n, k, v in runs if v["trades_changed"] > 0 and not v["flagged"]]
    unobservable = [(n, k) for n, k, v in runs if v["trades_changed"] == 0]
    caught_somewhere = {n: any(v["flagged"] for nn, _, v in runs if nn == n) for n in rows if n != "baseline"}
    criteria = {
        "F1": {"required": "correct fills audit clean on every baseline and trap run",
               "value": {"baselines": rows["baseline"], "trap": [t["correct"]["fills_clean"] for t in tr]},
               "pass": all(v["clean"] for v in rows["baseline"].values()) and all(t["correct"]["fills_clean"] for t in tr)},
        "F2": {"required": "every run in which a fault changed a trade is flagged", "value": {"missed": missed, "unobservable": unobservable},
               "pass": not missed},
        "F3": {"required": "every fault caught on at least one run", "value": caught_somewhere, "pass": all(caught_somewhere.values())},
        "F4": {"required": "impossible-fill trap flagged 5 of 5", "value": sum(t["entry_at_low"]["flagged"] for t in tr),
               "pass": all(t["entry_at_low"]["flagged"] for t in tr)},
        "F5": {"required": "identical in a new process", "value": same, "pass": same},
        "P1": {"required": "knife-edge strategy fully passes on at most 1 of 10 seeds", "value": sum(k["full_pass"] for k in kn),
               "pass": sum(k["full_pass"] for k in kn) <= 1},
    }
    report = {"trap_entry_at_low_passes_performance": sum(t["entry_at_low"]["performance_gates_alone"] for t in tr),
              "knife_development_passes": sum(k["development"] == "PASS" for k in kn),
              "knife_failed_checks": {c: sum(c in k["failed"] for k in kn) for c in sorted({c for k in kn for c in k["failed"]})}}
    commit, dirty = X.git_state()
    doc = {"study": "tester validation 6: fills and fragile parameters", "run_at": dt.datetime.now(dt.timezone.utc).isoformat(),
           "git_commit": commit, "git_dirty": dirty, "criteria": criteria, "report": report, "faults": rows, "trap": tr, "knife": kn}
    with open(os.path.join(HERE, "fill_results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    log = os.path.join(HERE, "fill_experiments.jsonl")
    for name, by in rows.items():
        X.append("synthetic_validation", "fill_fault:" + name, json.loads(json.dumps(by, default=str)), path=log, git=(commit, dirty))
    for k in kn:
        X.append("synthetic_validation", "syn_event@1:knife", json.loads(json.dumps(k, default=str)), path=log, git=(commit, dirty))
    print(json.dumps({"criteria": {k: (v["pass"], v["value"]) for k, v in criteria.items() if k != "F1"}, "report": report, "git_dirty": dirty},
                     indent=1, default=str))
    return 0


def real(root):
    protocol, psha = R.load_protocol()
    clean = n = 0
    for k in sorted(registry.keys()):
        s = registry.REGISTRY[k]()
        kind = s.definition.kind
        if not FC.applies(kind):
            continue
        ds = R.dataset(kind, root, protocol, "development")
        fa = FC.audit(R.run(s, ds, protocol), ds, kind, R.section(kind, protocol)[3])
        n += 1
        clean += fa["clean"]
        X.append("fill_audit", s.definition.key(), {"fingerprint": s.definition.fingerprint(), "protocol_sha256": psha, "data": ds.manifest,
                                                   "variants": 0, "verdict": "CLEAN" if fa["clean"] else "FLAGGED", "fill_audit": fa})
        print("  %-28s %s trades=%d %s" % (s.definition.key(), "CLEAN" if fa["clean"] else "FLAGGED", fa["checked"], fa["by_problem"]), flush=True)
    print("audited %d strategies, clean %d" % (n, clean))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study", action="store_true")
    ap.add_argument("--real", action="store_true")
    ap.add_argument("--root", default="../qdata")
    a = ap.parse_args()
    return real(a.root) if a.real else study(a.root)


if __name__ == "__main__":
    sys.exit(main())
