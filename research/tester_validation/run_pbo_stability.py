"""Pre-registration 8: PBO stability for opt_bull_put_spread, with synthetic controls. Development data only.

    python research/tester_validation/run_pbo_stability.py --root ../qdata

Writes pbo_stability.json beside this file. Appends nothing to the experiment registry and moves no status.
"""

import argparse
import copy
import datetime as dt
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.research import stats as S  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
from india_quant.strategy import registry  # noqa: E402
import rerun_liquidity as RL  # noqa: E402

SID = "opt_bull_put_spread"
LIMIT = 0.30
BLOCKS = (6, 8, 10, 12, 14)
OFFSETS = range(0, 6)
SEEDS = range(100)


def _month_shift(d, months):
    m = d.month - 1 + months
    return dt.date(d.year + m // 12, m % 12 + 1, 1)


def perturbations(vs, lo, hi):
    """-> [(family, label, pbo)] for one set of variant trades."""
    out = []
    for b in BLOCKS:
        out.append(("blocks", str(b), S.pbo_cscv(vs, lo, hi, b)["pbo"]))
    for k in OFFSETS:
        start = lo if k == 0 else _month_shift(lo, k)
        cut = {v: [t for t in tr if t["signal_date"] >= start] for v, tr in vs.items()}
        out.append(("boundaries", "start +%d months" % k, S.pbo_cscv(cut, start, hi, 10)["pbo"]))
    years = sorted({t["signal_date"].year for tr in vs.values() for t in tr})
    for y in years:
        cut = {v: [t for t in tr if t["signal_date"].year != y] for v, tr in vs.items()}
        out.append(("leave one year out", str(y), S.pbo_cscv(cut, lo, hi, 10)["pbo"]))
    dates = sorted({t["signal_date"] for tr in vs.values() for t in tr})
    for seed in SEEDS:
        rng = random.Random(seed)
        drop = set(rng.sample(dates, max(1, len(dates) // 10)))
        cut = {v: [t for t in tr if t["signal_date"] not in drop] for v, tr in vs.items()}
        out.append(("date subsampling", "seed %d" % seed, S.pbo_cscv(cut, lo, hi, 10)["pbo"]))
    return out


def summary(rows):
    vals = [p for _, _, p in rows if p is not None]
    fams = {}
    for f, _, p in rows:
        fams.setdefault(f, []).append(p)
    s = sorted(vals)
    return {"n": len(vals), "share_at_or_under_limit": round(sum(1 for p in vals if p <= LIMIT) / len(vals), 3),
            "min": s[0], "median": s[len(s) // 2], "max": s[-1],
            "by_family": {f: {"share_at_or_under_limit": round(sum(1 for p in v if p <= LIMIT) / len(v), 3), "min": min(v), "max": max(v)}
                          for f, v in fams.items()}}


def variants(s, ds, protocol, grid, slip=None):
    return {name: R.run(s if not ov else R.variant_of(s, ov), ds, protocol, slip_bps=slip) for name, ov in R.variants_for(s, grid)}


def reading(by_setting):
    base, adv = by_setting.get("base"), by_setting.get("adverse")
    if base and adv and base["share_at_or_under_limit"] >= 0.9 and adv["share_at_or_under_limit"] >= 0.9:
        return "stable pass"
    if base and base["share_at_or_under_limit"] <= 0.1:
        return "stable fail"
    return "unstable"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="../qdata")
    a = ap.parse_args()
    protocol, _ = R.load_protocol()
    lo, hi, _ = R.D.periods(protocol)["development"]
    out = {"run_at": dt.datetime.now(dt.timezone.utc).isoformat(), "git": X.git_state(), "protocol": protocol["version"], "limit": LIMIT}
    # opt_bull_put_spread
    s = registry.get(SID)
    grid = R.section("options", protocol)[1][SID]
    ds = R.dataset("options", a.root, protocol, "development")
    pol = RL.L.policy()
    settings = {}
    no_policy = copy.deepcopy(protocol)
    no_policy["execution"].pop("liquidity", None)
    settings["E4 (no liquidity policy)"] = variants(s, ds, no_policy, grid)
    for name in ("base", "adverse", "severe"):
        sc = pol["scenarios"][name]
        with RL.policy_override(thin_slippage_bps=sc["options_slippage_bps"] * sc["thin_multiple"]):
            settings[name] = variants(s, ds, protocol, grid, slip=sc["options_slippage_bps"])
    res = {}
    for name, vs in settings.items():
        rows = perturbations(vs, lo, hi)
        res[name] = dict(summary(rows), protocol_value=S.pbo_cscv(vs, lo, hi, protocol["pbo"]["blocks"])["pbo"],
                         variant_avg_r={v: S.summary(tr).get("avg_r_net") for v, tr in vs.items()}, rows=rows)
        print("  %-26s share<=%.2f: %.3f  min %.3f  median %.3f  max %.3f  (protocol %.3f)" % (
            name, LIMIT, res[name]["share_at_or_under_limit"], res[name]["min"], res[name]["median"], res[name]["max"],
            res[name]["protocol_value"]), flush=True)
    out[SID] = {"settings": res, "reading": reading(res)}
    # synthetic controls
    ctrl = {}
    for label, seed, edge in (("strong (planted edge)", 1000, 1.2), ("zero (no edge)", 1001, 0.0)):
        sds, _ = Y.market_dataset(Y.Market(seed=seed, edge_pct=edge, event_prob=0.01))
        sv = {name: R.run(Y.SynEventStrategy() if not ov else R.variant_of(Y.SynEventStrategy(), ov), sds, protocol)
              for name, ov in R.variants_for(Y.SynEventStrategy(), Y.GRIDS["syn_event"])}
        rows = perturbations(sv, lo, hi)
        ctrl[label] = dict(summary(rows), protocol_value=S.pbo_cscv(sv, lo, hi, protocol["pbo"]["blocks"])["pbo"], rows=rows)
        print("  control %-20s share<=%.2f: %.3f  min %.3f  median %.3f  max %.3f" % (
            label, LIMIT, ctrl[label]["share_at_or_under_limit"], ctrl[label]["min"], ctrl[label]["median"], ctrl[label]["max"]), flush=True)
    out["controls"] = ctrl
    print("reading:", out[SID]["reading"])
    with open(os.path.join(HERE, "pbo_stability.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1, sort_keys=True, default=str)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
