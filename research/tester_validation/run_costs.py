"""Tester validation 5 (PREREGISTRATION_5_costs.md): does the tester catch incorrect transaction costs?

    python research/tester_validation/run_costs.py --study --root ../qdata
    python research/tester_validation/run_costs.py --real --root ../qdata

--study plants faults in the cost schedule and in the engines, and checks the sweep and the gate's reconciliation catch each;
it also judges a strategy that is profitable only before costs. Futures faults are tried on the real development futures data
(no P&L is reported). Writes cost_results.json and cost_experiments.jsonl beside this file. --real reconciles every cash and
futures strategy on the real development data and records it in research/experiments.jsonl; it moves no status.
"""

import argparse
import contextlib
import copy
import datetime as dt
import json
import os
import subprocess
import sys
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from india_quant import costs  # noqa: E402
from india_quant.futures import sim as fsim  # noqa: E402
from india_quant.research import cost_check as K  # noqa: E402
from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
from india_quant.strategy import registry, sim  # noqa: E402

TRAP_SEEDS = list(range(5000, 5005))
TRAP_EDGE = 0.4
FAULT_SEED = TRAP_SEEDS[0]
FUTURES_STRATEGIES = ("fut_tsmom", "fut_turn_of_month")      # one with rolls held over months, one short-lived


# ---------------------------------------------------------------- planted faults


def _rules(doc, component, segment):
    return [r for r in doc["rules"] if r["component"] == component and segment in r["segments"]]


def _drop(doc, component, segment):
    for r in _rules(doc, component, segment):
        r["segments"] = [s for s in r["segments"] if s != segment]
    doc["rules"] = [r for r in doc["rules"] if r["segments"]]


def t_intraday_stt(doc):
    _drop(doc, "stt", "cash_intraday")


def t_delivery_stt_sell_only(doc):
    _rules(doc, "stt", "cash_delivery")[0]["side"] = "sell"


def t_stamp_both_sides(doc):
    _rules(doc, "stamp", "cash_delivery")[0]["side"] = "both"


def t_gst_without_exchange(doc):
    _rules(doc, "gst", "cash_delivery")[0]["on"] = ["brokerage", "sebi"]


def t_cash_exchange_tenth(doc):
    r = [r for r in _rules(doc, "exchange", "cash_delivery") if r["effective_from"] == "2024-10-01"][0]
    r["rate_pct"] /= 10


def t_no_dp(doc):
    _drop(doc, "dp", "cash_delivery")


def t_no_sebi(doc):
    doc["rules"] = [r for r in doc["rules"] if r["component"] != "sebi"]


def t_no_brokerage_cap(doc):
    r = _rules(doc, "brokerage", "cash_intraday")[0]
    r["segments"] = ["futures"]
    doc["rules"].append(dict(r, segments=["cash_intraday"], type="pct"))


def t_futures_stt_late(doc):
    a, b = [r for r in _rules(doc, "stt", "futures") if r["effective_from"] in ("2023-04-01", "2024-10-01")]
    a["effective_to"], b["effective_from"] = "2025-03-31", "2025-04-01"


def t_no_futures_stamp(doc):
    _drop(doc, "stamp", "futures")


def t_zero_costs(doc):
    doc["rules"] = []


TABLE_FAULTS = {f.__name__[2:]: f for f in (t_intraday_stt, t_delivery_stt_sell_only, t_stamp_both_sides, t_gst_without_exchange,
                                            t_cash_exchange_tenth, t_no_dp, t_no_sebi, t_no_brokerage_cap, t_futures_stt_late,
                                            t_no_futures_stamp, t_zero_costs)}
FUTURES_FAULTS = {"futures_stt_late", "no_futures_stamp", "no_sebi", "zero_costs", "skipped_roll_costs"}


@contextlib.contextmanager
def table_fault(fn):
    good = costs.schedule()
    bad = copy.deepcopy(good)
    fn(bad)
    costs._SCHEDULES["zerodha_nse"] = bad
    try:
        yield
    finally:
        costs._SCHEDULES["zerodha_nse"] = good


@contextlib.contextmanager
def wrong_segment():
    """Every cash trade charged as delivery, whatever its dates."""
    real = costs.round_trip
    with mock.patch.object(sim.costs, "round_trip", lambda seg, *a, **k: real("cash_delivery", *a, **k)):
        yield


@contextlib.contextmanager
def costs_not_subtracted():
    real = sim.size_and_cost

    def fake(t, sizing=None, schedule="zerodha_nse", bars=None):
        ok = real(t, sizing, schedule, bars=bars)
        if ok:
            t.update(net=t["gross"], r_net=round(t["gross"] / (t["risk"] * t["shares"]), 4))
        return ok
    with mock.patch.object(sim, "size_and_cost", fake):
        yield


@contextlib.contextmanager
def skipped_roll_costs():
    real = fsim.cost_trade

    def fake(t, bars, schedule="zerodha_nse"):
        rolls = t["roll_indices"]
        t["roll_indices"] = []
        real(t, bars, schedule)
        t["roll_indices"] = rolls
        return t
    with mock.patch.object(fsim, "cost_trade", fake):
        yield


ENGINE_FAULTS = {"wrong_segment": wrong_segment, "costs_not_subtracted": costs_not_subtracted, "skipped_roll_costs": skipped_roll_costs}


def fault_context(name):
    return table_fault(TABLE_FAULTS[name]) if name in TABLE_FAULTS else ENGINE_FAULTS[name]()


# ---------------------------------------------------------------- study


def cash_market(seed):
    ds, _ = Y.market_dataset(Y.Market(seed=seed, edge_pct=TRAP_EDGE, event_prob=0.01))
    return ds


def _gate(s, ds, protocol):
    trades, st, checks, verdict = R.judge_development(s, ds, protocol, look_ahead=False)
    rc = [c for c in checks if c["name"] == "costs reconcile"][0]
    perf = all(c["pass"] for c in checks if c["name"] not in ("costs reconcile", "no survivorship gap", "fills realistic"))
    return trades, st, rc, perf, verdict


def _cost_fingerprint(trades):
    return sorted((t["symbol"], str(t["entry_date"]), t["costs"], t["net"], t["r_net"]) for t in trades)


def faults(root, protocol):
    s_cash = Y.SynEventStrategy()
    ds_cash = cash_market(FAULT_SEED)
    base_cash, _, rc0, _, _ = _gate(s_cash, ds_cash, protocol)
    fut = {}
    if root:
        ds_fut = R.dataset("futures", root, protocol, "development")
        for sid in FUTURES_STRATEGIES:
            s = registry.get(sid)
            tr, _, rc, _, _ = _gate(s, ds_fut, protocol)
            fut[sid] = (s, tr, rc)
    rows = {}
    for name in list(TABLE_FAULTS) + list(ENGINE_FAULTS):
        with fault_context(name):
            sw = K.sweep(costs.order_costs) if name in TABLE_FAULTS else {"clean": True, "problems_total": 0}
            tr, _, rc, _, _ = _gate(s_cash, ds_cash, protocol)
            row = {"sweep_flagged": not sw["clean"], "sweep_problems": sw["problems_total"],
                   "cash_trades_changed": sum(a != b for a, b in zip(_cost_fingerprint(tr), _cost_fingerprint(base_cash))),
                   "cash_gate_flagged": not rc["pass"], "cash_gate_problems": rc["value"]}
            if name in FUTURES_FAULTS and fut:
                for sid, (s, base, _) in fut.items():
                    ftr, _, frc, _, _ = _gate(s, ds_fut, protocol)
                    row["futures_" + sid] = {"trades_changed": sum(a != b for a, b in zip(_cost_fingerprint(ftr), _cost_fingerprint(base))),
                                             "gate_flagged": not frc["pass"], "gate_problems": frc["value"]}
        observable = row["sweep_flagged"] or row["cash_trades_changed"] > 0 or any(
            v["trades_changed"] > 0 for k, v in row.items() if k.startswith("futures_"))
        caught = row["sweep_flagged"] or row["cash_gate_flagged"] or any(v["gate_flagged"] for k, v in row.items() if k.startswith("futures_"))
        # a gate that saw changed trades must have flagged them
        gate_missed = (row["cash_trades_changed"] > 0 and not row["cash_gate_flagged"]) or any(
            v["trades_changed"] > 0 and not v["gate_flagged"] for k, v in row.items() if k.startswith("futures_"))
        row.update(observable=observable, caught=caught, gate_missed=gate_missed)
        rows[name] = row
        print("  %-24s %s" % (name, json.dumps(row)), flush=True)
    clean = {"cash": rc0["pass"], **{sid: v[2]["pass"] for sid, v in fut.items()}}
    return rows, clean, (len(base_cash), {sid: len(v[1]) for sid, v in fut.items()})


def trap(protocol):
    out = []
    for seed in TRAP_SEEDS:
        ds = cash_market(seed)
        s = Y.SynEventStrategy()
        _, st, rc, perf, verdict = _gate(s, ds, protocol)
        _, numbers, vchecks, val, _ = R.judge_validation(s, ds, protocol, Y.EVENT_GRID)
        with table_fault(t_zero_costs):
            _, st0, rc0, perf0, _ = _gate(s, ds, protocol)
            _, _, _, val0, _ = R.judge_validation(s, ds, protocol, Y.EVENT_GRID)
        out.append({"seed": seed, "trades": st["trades"], "avg_r": st["avg_r"], "avg_r_net": st["avg_r_net"],
                    "correct": {"development": verdict, "validation": val, "performance_gates_alone": perf and val == "PASS",
                                "reconciled": rc["pass"]},
                    "zero_costs": {"avg_r_net": st0["avg_r_net"], "performance_gates_alone": perf0 and val0 == "PASS",
                                   "flagged": not rc0["pass"], "problems": rc0["value"]}})
        print("  trap %d %s" % (seed, json.dumps(out[-1], default=str)), flush=True)
    return out


def hand_examples():
    """Worked by hand in PREREGISTRATION_5_costs.md."""
    ex = [("cash_delivery", "2025-01-15", "buy", 1e5, 118.7406), ("cash_intraday", "2025-01-15", "sell", 2e5, 81.0812),
          ("futures", "2023-06-01", "sell", 1e6, 173.38), ("options", "2022-03-10", "buy", 5000.0, 26.882906)]
    return [{"order": e[:4], "hand": e[4], "engine": round(costs.order_costs(e[0], dt.date.fromisoformat(e[1]), e[2], e[3]).total, 6),
             "match": abs(costs.order_costs(e[0], dt.date.fromisoformat(e[1]), e[2], e[3]).total - e[4]) <= 0.01} for e in ex]


def repeat_in_new_process():
    code = ("import json,sys; sys.path.insert(0, %r); from research.tester_validation import run_costs as S; "
            "from india_quant.research import runner as R; p,_=R.load_protocol(); "
            "tr,_,rc,_,_=S._gate(S.Y.SynEventStrategy(), S.cash_market(S.FAULT_SEED), p); print(json.dumps([rc, S._cost_fingerprint(tr)], default=str))")
    root = os.path.dirname(os.path.dirname(HERE))
    return subprocess.run([sys.executable, "-c", code % root], capture_output=True, text=True, check=True, cwd=root).stdout.strip()


def study(root):
    protocol, _ = R.load_protocol()
    sw = K.sweep(costs.order_costs)
    hands = hand_examples()
    rows, clean, counts = faults(root, protocol)
    tr = trap(protocol)
    tr0, _, rc0, _, _ = _gate(Y.SynEventStrategy(), cash_market(FAULT_SEED), protocol)
    same = json.dumps([rc0, _cost_fingerprint(tr0)], default=str) == repeat_in_new_process()
    missed = [k for k, v in rows.items() if v["observable"] and not v["caught"]]
    gate_missed = [k for k, v in rows.items() if v["gate_missed"]]
    criteria = {
        "C1": {"required": "engine equals reference on the whole sweep", "value": {k: sw[k] for k in ("compared", "problems_total", "worst_inr")},
               "pass": sw["clean"]},
        "C2": {"required": "4 of 4 hand examples within Rs 0.01", "value": hands, "pass": all(h["match"] for h in hands)},
        "C3": {"required": "every observable fault caught", "value": {"faults": len(rows), "observable": sum(v["observable"] for v in rows.values()),
                                                                     "missed": missed}, "pass": not missed},
        "C4": {"required": "no gate run with changed trades left unflagged", "value": gate_missed, "pass": not gate_missed},
        "C5": {"required": "correct costs reconcile clean on every run", "value": {"fault_baselines": clean, "trap_seeds": [t["correct"]["reconciled"] for t in tr]},
               "pass": all(clean.values()) and all(t["correct"]["reconciled"] for t in tr)},
        "C6": {"required": "the cost-only strategy fails 5 of 5 with correct costs; the zero-cost fault is flagged 5 of 5",
               "value": {"fails_with_costs": sum(not t["correct"]["performance_gates_alone"] for t in tr),
                         "zero_cost_flagged": sum(t["zero_costs"]["flagged"] for t in tr)},
               "pass": all(not t["correct"]["performance_gates_alone"] for t in tr) and all(t["zero_costs"]["flagged"] for t in tr)},
        "C7": {"required": "identical in a new process", "value": same, "pass": same},
    }
    commit, dirty = X.git_state()
    doc = {"study": "tester validation 5: transaction costs", "run_at": dt.datetime.now(dt.timezone.utc).isoformat(), "git_commit": commit,
           "git_dirty": dirty, "criteria": criteria, "faults": rows, "trap": tr, "trade_counts": counts,
           "note": "C8 (real data) and C9 (earlier validations) are recorded separately: --real, run_study.py, run_lookahead.py, run_survivorship.py"}
    with open(os.path.join(HERE, "cost_results.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    log = os.path.join(HERE, "cost_experiments.jsonl")
    for name, row in rows.items():
        X.append("synthetic_validation", "cost_fault:" + name, dict(row), path=log, git=(commit, dirty))
    for t in tr:
        X.append("synthetic_validation", "syn_event@1", json.loads(json.dumps(t, default=str)), path=log, git=(commit, dirty))
    print(json.dumps({"criteria": {k: (v["pass"], v["value"]) for k, v in criteria.items() if k != "C2"}, "git_dirty": dirty}, indent=1, default=str))
    return 0


def real(root):
    protocol, psha = R.load_protocol()
    clean, n = 0, 0
    for k in sorted(registry.keys()):
        s = registry.REGISTRY[k]()
        kind = s.definition.kind
        if not K.applies(kind):
            continue
        ds = R.dataset(kind, root, protocol, "development")
        trades = R.run(s, ds, protocol)
        rc = K.reconcile(trades, ds, kind)
        n += 1
        clean += rc["clean"]
        X.append("cost_reconciliation", s.definition.key(), {"fingerprint": s.definition.fingerprint(), "protocol_sha256": psha,
                                                            "data": ds.manifest, "variants": 0, "verdict": "CLEAN" if rc["clean"] else "FLAGGED",
                                                            "reconciliation": rc})
        print("  %-28s %s trades=%d %s" % (s.definition.key(), "CLEAN" if rc["clean"] else "FLAGGED", rc["checked"], rc["by_problem"]), flush=True)
    print("reconciled %d strategies, clean %d" % (n, clean))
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
