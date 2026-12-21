"""The three research stages, each judged by the frozen protocol (config/research/protocol.json).

    development(id)  base rules on the development period          -> BACKTESTED or REJECTED
    validation(id)   bootstrap, stressed costs, walk-forward,
                     parameter sensitivity, PBO, breadth           -> VALIDATION or REJECTED
    holdout(id)      once per id@version, only from VALIDATION,
                     only from a committed tree                    -> PAPER_APPROVED or REJECTED

Every stage writes an experiment record (experiments.py), a report (research/reports/) and the
trades (data root, reports/experiments/), and moves the lifecycle status (strategy/registry.py).
No stage can be repeated to get a different answer: a rejected strategy comes back only as a
new version with new rules, and its old runs stay in the registry.
"""

import csv
import dataclasses
import datetime as _dt
import gzip
import hashlib
import itertools
import json
from pathlib import Path

from ..futures import sim as fsim
from ..options import sim as osim
from ..strategy import registry, sim
from . import causality as C
from . import data as D
from . import cost_check as K
from . import options_check as OC
from . import fill_check as FC
from . import survivorship as SV
from . import experiments as X
from . import stats as S

ROOT = Path(__file__).resolve().parent.parent.parent
PROTOCOL = ROOT / "config" / "research" / "protocol.json"
PROTOCOL_LOCK = ROOT / "research" / "protocol_lock.json"
REPORTS = ROOT / "research" / "reports"


class ResearchError(RuntimeError):
    pass


# ---------------------------------------------------------------- protocol

def _canon(doc):
    return hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()


def load_protocol(path=PROTOCOL, lock_path=PROTOCOL_LOCK, require_lock=True):
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    sha = _canon(doc)
    if require_lock:
        if not Path(lock_path).exists():
            raise ResearchError("the protocol is not locked: python -m india_quant.research lock-protocol")
        lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
        if lock.get("sha256") != sha:
            raise ResearchError("config/research/protocol.json differs from its lock (%s... vs %s...): a protocol "
                                "change needs a new version and a new lock" % (sha[:10], lock.get("sha256", "")[:10]))
    return doc, sha


def lock_protocol(path=PROTOCOL, lock_path=PROTOCOL_LOCK, now=None):
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    sha = _canon(doc)
    lp = Path(lock_path)
    if lp.exists():
        old = json.loads(lp.read_text(encoding="utf-8"))
        if old.get("sha256") == sha:
            return old
        if old.get("version") == doc.get("version"):
            raise ResearchError("protocol version %s is already locked with other content: bump its version"
                                % doc.get("version"))
    rec = {"version": doc.get("version"), "sha256": sha,
           "locked_at": (now or _dt.datetime.now(_dt.timezone.utc)).isoformat()}
    lp.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return rec


# ---------------------------------------------------------------- running a strategy

class Gated:
    """Wraps a strategy so it signals only on universe members, and only inside [lo, hi] (no trade is
    simulated, or costed, outside the period)."""

    def __init__(self, inner, lo=None, hi=None):
        self.inner, self.lo, self.hi = inner, lo, hi

    def _in(self, d):
        return (self.lo is None or d >= self.lo) and (self.hi is None or d <= self.hi)

    @property
    def definition(self):
        return self.inner.definition

    def prepare(self, bars, ctx):
        return self.inner.prepare(bars, ctx)

    def signal_at(self, i, bars, f, ctx):
        return self.inner.signal_at(i, bars, f, ctx) if bars[i].get("u") and self._in(bars[i]["d"]) else None

    def exit_plan(self, i, bars, f, ctx):
        return self.inner.exit_plan(i, bars, f, ctx)

    def rebalance_dates(self, calendar):
        return self.inner.rebalance_dates(calendar)

    @property
    def HOLD_WHILE_SELECTED(self):          # momentum v2 (fix plan B9): kept names are one trade
        return getattr(self.inner, "HOLD_WHILE_SELECTED", False)

    def select(self, d, snapshot, ctx):
        if not self._in(d):
            return []
        return self.inner.select(d, {s: v for s, v in snapshot.items() if v[1][v[0]].get("u")}, ctx)


class OptGated:
    """Wraps an options strategy so it signals only inside [lo, hi]."""

    def __init__(self, inner, lo, hi):
        self.inner, self.lo, self.hi = inner, lo, hi

    @property
    def definition(self):
        return self.inner.definition

    def prepare(self, bars, ctx):
        return self.inner.prepare(bars, ctx)

    def structure_at(self, i, bars, f, chain, sym, ctx):
        return self.inner.structure_at(i, bars, f, chain, sym, ctx) if self.lo <= bars[i]["d"] <= self.hi else None


class FutGated:
    """Wraps a futures strategy so it signals only inside [lo, hi]."""

    def __init__(self, inner, lo, hi):
        self.inner, self.lo, self.hi = inner, lo, hi

    @property
    def definition(self):
        return self.inner.definition

    def prepare(self, bars, ctx):
        return self.inner.prepare(bars, ctx)

    def signal_at(self, i, bars, f, ctx):
        return self.inner.signal_at(i, bars, f, ctx) if self.lo <= bars[i]["d"] <= self.hi else None

    def exit_plan(self, i, bars, f, ctx, direction):
        return self.inner.exit_plan(i, bars, f, ctx, direction)


SKIPPED = {}        # strategy key -> entries the last run skipped, with the reason (execution-liquidity policy)


def liquidity_policy(spec):
    """The policy file named by the protocol, checked against the version the protocol froze."""
    from .. import liquidity as L
    pol = L.policy()
    if str(pol.get("version")) != str(spec.get("version")):
        raise ResearchError("config/execution/liquidity.json is version %s; protocol froze %s" % (pol.get("version"), spec.get("version")))
    return pol


def pbo_rule(strategy, protocol):
    """"single" (10 blocks) for every strategy registered on or before protocol pbo.distribution_from; "distribution" (the median
    over the pre-registered evaluation set) for later ones. Synthetic, unregistered strategies keep "single", as recorded."""
    since = protocol["pbo"].get("distribution_from")
    if not since:
        return "single"
    h = registry.history(strategy.definition.id)
    if not h:
        return "single"
    return "distribution" if h[0]["date"] > since else "single"


def pbo_gated(strategy, protocol):
    """Protocol v22: PBO is a validation gate only for strategy versions registered on or before pbo.gate_until (no
    recorded verdict can move); a later version has it computed and reported, never as a reason to fail. Synthetic,
    unregistered strategies keep the gate, as recorded in the calibration."""
    until = protocol["pbo"].get("gate_until")
    if not until:
        return True
    try:
        h = registry.history(strategy.definition.id)
    except Exception:
        h = []
    if not h:
        return True
    d = strategy.definition
    mine = [x for x in h if str(x.get("version", "1")) == str(d.version)]
    if not mine:
        return False            # a version with no status entry yet is newer than every recorded one
    return mine[0]["date"] <= until


def section(kind, protocol):
    """The protocol parts a strategy kind is judged by: (gates, grids, stress, slippage_bps)."""
    if kind in ("futures", "options"):
        fu = protocol[kind]
        return fu["gates"], fu["grids"], fu["stress"], fu["execution"]["slippage_bps"]
    return protocol["gates"], protocol["grids"], protocol["stress"], protocol["execution"]["slippage_bps"]


def dataset(kind, root, protocol, period):
    if kind == "options":
        return D.load_options(root, protocol, period)
    return D.load_futures(root, protocol, period) if kind == "futures" else D.load(root, protocol, period)


def variant(strategy_id, overrides=None):
    """A registered strategy with some parameters changed (a research variant, never registered)."""
    return variant_of(registry.get(strategy_id), overrides)


def variant_of(base, overrides=None):
    """Any strategy instance with some parameters changed."""
    if not overrides:
        return base
    dfn = base.definition
    p = dict(dfn.params)
    for k in overrides:
        if k not in p:
            raise ResearchError("%s has no parameter %s" % (dfn.id, k))
    p.update(overrides)
    tag = ",".join("%s=%s" % (k, overrides[k]) for k in sorted(overrides))
    inst = type(base)()
    inst.DEFINITION = dataclasses.replace(dfn, params=tuple((k, p[k]) for k, _ in dfn.params),
                                          version="%s+%s" % (dfn.version, tag))
    return inst


def run(strategy, ds, protocol, slip_bps=None, sizing=None, keep_suspect=False):
    """Trades whose signal lies in the dataset's period, suspect windows removed (kept and tagged
    suspect=True with keep_suspect, to measure what dropping them changes), each tagged with its
    universe half."""
    ex = protocol["execution"]
    kind = strategy.definition.kind
    slip = section(kind, protocol)[3] if slip_bps is None else slip_bps
    sizing = sizing or ex["sizing"]
    lo, hi, _ = D.periods(protocol)[ds.period]
    if kind in ("futures", "options"):
        if kind == "futures":
            trades, _ = fsim.run_futures(FutGated(strategy, lo, hi), ds.bars, ds.context, slip)
        else:
            pol = liquidity_policy(ex["liquidity"]) if ex.get("liquidity") else None
            trades, ds.manifest["unfilled_attempts"] = osim.run_options(OptGated(strategy, lo, hi), ds.bars,
                                                                        ds.context["chain"], ds.context, slip, liquidity=pol)
        out = []
        for t in trades:
            if lo <= t["signal_date"] <= hi:
                t["half"] = t["symbol"]
                out.append(t)
        return out
    g = Gated(strategy, lo, hi)
    if ex.get("liquidity") and "liquidity" not in sizing:     # protocol v17: the execution-liquidity policy
        sizing = dict(sizing, liquidity=liquidity_policy(ex["liquidity"]))
    skipped = []
    if kind == "per_stock":
        trades, _ = sim.run_per_stock(g, ds.bars, ds.context, sizing, slip, ds.force_end, skipped)
    elif kind == "cross_sectional":
        trades, _ = sim.run_cross_sectional(g, ds.bars, ds.calendar, ds.context, sizing, slip, ds.force_end, skipped)
    else:
        raise ResearchError("%s is intraday: not testable on daily data" % strategy.definition.key())
    SKIPPED[strategy.definition.key()] = [x for x in skipped if lo <= x["signal_date"] <= hi]
    out = []
    for t in trades:
        if not lo <= t["signal_date"] <= hi:
            continue
        bars = ds.bars[t["symbol"]]
        si = t["entry_index"] - 1
        bad = ds.suspect.get(t["symbol"])
        if bad:
            w0, w1 = bars[max(0, si - 63)]["d"], bars[t["exit_index"]]["d"]
            if any(w0 <= d <= w1 for d in bad):
                if not keep_suspect:
                    continue
                t["suspect"] = True
        rank = bars[si].get("rank")
        t["half"] = "top100" if rank is not None and rank <= 100 else "next100"
        out.append(t)
    return out


def grid_variants(strategy_id, protocol):
    """[(name, overrides)] for the pre-registered grid; the base rules first."""
    base_s = registry.get(strategy_id)
    return variants_for(base_s, section(base_s.definition.kind, protocol)[1].get(strategy_id))


def variants_for(strategy, grid):
    """[(name, overrides)] for a grid around a strategy's own parameters; the base rules first."""
    base = strategy.definition.p
    out = [("base", {})]
    if not grid:
        return out
    keys = sorted(grid)
    for vals in itertools.product(*(grid[k] for k in keys)):
        ov = {k: v for k, v in zip(keys, vals) if v != base[k]}
        if ov:
            out.append((",".join("%s=%s" % (k, ov[k]) for k in sorted(ov)), ov))
    return out


# ---------------------------------------------------------------- outputs

def save_trades(root, name, trades):
    d = Path(root) / "reports" / "experiments"
    d.mkdir(parents=True, exist_ok=True)
    p = d / (name + ".csv.gz")
    cols = ["symbol", "signal_date", "entry_date", "exit_date", "direction", "entry", "stop", "target", "exit",
            "exit_why", "shares", "segment", "rolls", "expiry", "strikes", "stale_legs", "r", "r_net", "gross", "costs",
            "net", "half", "reason", "turnover_inr", "risk", "weight"]
    with gzip.open(p, "wt", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for t in sorted(trades, key=lambda t: (t["signal_date"], t["symbol"])):
            w.writerow([t.get(c) for c in cols])
    if any(t.get("legs") for t in trades):            # options: every leg beside the trades file, linked by symbol and signal date
        lp = d / (name + "_legs.csv.gz")
        rows = [dict({"symbol": t["symbol"], "signal_date": t["signal_date"], "strategy": t.get("strategy")},
                     **{k: (json.dumps(v, sort_keys=True) if isinstance(v, dict) else v) for k, v in g.items()})
                for t in sorted(trades, key=lambda t: (t["signal_date"], t["symbol"])) for g in t.get("legs") or []]
        with gzip.open(lp, "wt", encoding="utf-8", newline="") as fh:
            fields = list(dict.fromkeys(k for r in rows for k in r))          # optional leg fields (late fills) included
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
    return str(p), hashlib.sha256(p.read_bytes()).hexdigest()


def _fname(key):
    return key.replace("@", "_v")


def write_report(key, stage, verdict, checks, numbers, notes, exp_id):
    REPORTS.mkdir(parents=True, exist_ok=True)
    p = REPORTS / ("%s_%s.md" % (_fname(key), stage))
    if stage.startswith("revision") and p.exists():      # a later revision never overwrites an earlier one's report
        p = REPORTS / ("%s_%s_%s.md" % (_fname(key), stage, exp_id))
    lines = ["# %s: %s stage" % (key, stage), "",
             "Experiment %s, %s. Verdict: **%s**." % (exp_id, _dt.date.today().isoformat(), verdict), "",
             "| check | rule | value | pass |", "| --- | --- | --- | --- |"]
    for c in checks:
        lines.append("| %s | %s | %s | %s |" % (c["name"], c["rule"], c["value"], "yes" if c["pass"] else "**no**"))
    lines += ["", "```json", json.dumps(numbers, indent=1, default=str), "```", ""]
    lines += ["- " + n for n in notes]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(p.relative_to(ROOT)).replace("\\", "/")


def _check(name, rule, value, ok):
    return {"name": name, "rule": rule, "value": value, "pass": bool(ok)}


NOTES = [
    "Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops "
    "is closed at its last close and counted.",
    "Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast "
    "of profit.",
]


def _min_trades(kind, gate):
    return gate["min_trades_cross_sectional"] if kind == "cross_sectional" else gate["min_trades"]


def _set_status(sid, new, reason, evidence, status_path):
    registry.set_status(sid, new, reason, evidence, status_path=status_path)


# ---------------------------------------------------------------- stages

def judge_development(s, ds, protocol, look_ahead=True):
    """The development gate on a strategy and a dataset, with no side effects: nothing is recorded and no
    status moves. The research stages and the synthetic tester validation both judge through this function,
    so what the validation proves is about the real gate. look_ahead=False leaves out the look-ahead audit, only
    to measure what the performance checks see without it. -> (trades, summary, checks, verdict)."""
    trades = run(s, ds, protocol)
    st = S.summary(trades)
    st["performance"] = S.performance(trades, *D.periods(protocol)[ds.period][:2])
    if "unfilled_attempts" in ds.manifest:
        st["unfilled_attempts"] = ds.manifest.pop("unfilled_attempts")
        st["stale_legs"] = sum(t.get("stale_legs", 0) for t in trades)
    if s.definition.key() in SKIPPED:
        sk = SKIPPED[s.definition.key()]
        st["skipped_entries"] = {"total": len(sk), "by_reason": {r: sum(1 for x in sk if x["reason"] == r) for r in {x["reason"] for x in sk}}}
    gate = section(s.definition.kind, protocol)[0]["development"]
    mt = _min_trades(s.definition.kind, gate)
    checks = [_check("trades", ">= %d" % mt, st["trades"], st["trades"] >= mt),
              _check("average net R", "> %s" % gate["avg_r_net_gt"], st.get("avg_r_net"),
                     (st.get("avg_r_net") or 0) > gate["avg_r_net_gt"]),
              _check("profit factor (net)", ">= %s" % gate["profit_factor_ge"], st.get("profit_factor"),
                     (st.get("profit_factor") or 0) >= gate["profit_factor_ge"])]
    if s.definition.kind in ("per_stock", "cross_sectional"):
        sv = SV.check(ds, *D.periods(protocol)[ds.period][:2])
        st["survivorship_check"] = sv
        checks.append(_check("no survivorship gap", "every security in the instrument master is a candidate",
                             sv["missing_total"], sv["clean"]))
    if FC.applies(s.definition.kind):
        fa = FC.audit(trades, ds, s.definition.kind, section(s.definition.kind, protocol)[3])
        st["fill_audit"] = fa
        checks.append(_check("fills realistic", "every fill a price its bar traded, by its rule, within volume",
                             fa["problems_total"], fa["clean"]))
    if K.applies(s.definition.kind):
        rc = K.reconcile(trades, ds, s.definition.kind)
        st["cost_reconciliation"] = rc
        checks.append(_check("costs reconcile", "every trade re-priced by the independent reference: segment, orders, subtraction",
                             rc["problems_total"], rc["clean"]))
    if s.definition.kind == "options":           # protocol v16: the same two checks, on each leg
        slip = section("options", protocol)[3]
        fa = OC.audit_fills(trades, ds.context["chain"], slip)
        rc = OC.reconcile(trades)
        st["fill_audit"], st["cost_reconciliation"] = fa, rc
        st["options_liquidity"] = OC.liquidity(trades, s.definition.p.get("min_contracts"))   # reported, not judged
        checks.append(_check("fills realistic", "every leg filled at its contract's price, by its rule", fa["problems_total"], fa["clean"]))
        checks.append(_check("costs reconcile", "legs complete and closed, values, P&L, costs (reference) and max loss reconcile",
                             rc["problems_total"], rc["clean"]))
    if look_ahead:
        au = C.audit(s, ds, protocol, run)
        st["look_ahead_audit"] = au
        checks.append(_check("no look-ahead", "0 differences on data cut at the decision", au["by_test"], au["clean"]))
    return trades, st, checks, "PASS" if all(c["pass"] for c in checks) else "FAIL"


def _walk_forward(variants, base, first_signal, years):
    """Choose each year's variant using outcomes known before the year began."""
    oos, folds, chosen, eligible_counts = [], {}, {}, {}
    for year in years:
        cutoff = _dt.date(year, 1, 1)
        best, best_mean = "base", None
        eligible_counts[year] = {}
        for name, trades in variants.items():
            train = [t["r_net"] for t in trades
                     if first_signal <= t["signal_date"] < cutoff
                     and t["exit_date"] < cutoff and t.get("r_net") is not None
                     and t.get("exit_why") != "data ended"]
            eligible_counts[year][name] = len(train)
            if len(train) < 30:
                continue
            mean = S.mean(train)
            if best_mean is None or mean > best_mean + 1e-12:
                best, best_mean = name, mean
        chosen[year] = best  # The frozen base is the fallback when no variant qualifies.
        oos.extend(t for t in variants[best] if t["signal_date"].year == year)
        outcomes = [t["r_net"] for t in base if t["signal_date"].year == year]
        folds[year] = round(S.mean(outcomes), 4) if outcomes else None
    return oos, folds, chosen, eligible_counts


def judge_validation(s, ds, protocol, grid):
    """The validation gate on a strategy, its grid and a dataset, with no side effects.
    -> (base trades, numbers, checks, verdict, number of variants)."""
    kind = s.definition.kind
    gates, _, stress, _ = section(kind, protocol)
    lo, hi, _ = D.periods(protocol)["development"]
    base = run(s, ds, protocol)
    base_unfilled = ds.manifest.pop("unfilled_attempts", None)
    vs = {name: (base if not ov else run(variant_of(s, ov), ds, protocol)) for name, ov in variants_for(s, grid)}
    g = gates["validation"]
    st = S.summary(base)
    st["performance"] = S.performance(base, lo, hi)
    ds.manifest.pop("unfilled_attempts", None)
    if base_unfilled is not None:
        st["unfilled_attempts"] = base_unfilled
        st["stale_legs"] = sum(t.get("stale_legs", 0) for t in base)
    bs = S.block_bootstrap(base, **{k: protocol["bootstrap"][k] for k in ("resamples", "seed", "lower_pct")})
    s_cost = S.summary(S.recost(base, stress["cost_multiplier"]))
    s_slip = S.summary(run(s, ds, protocol, slip_bps=stress["slippage_bps"]))
    s_slip20 = S.summary(run(s, ds, protocol, slip_bps=stress["info_slippage_bps"]))
    wf_oos, folds, chosen, eligible_counts = _walk_forward(
        vs, base, lo, map(int, protocol["walk_forward"]["folds"]))
    pos_folds = sum(1 for v in folds.values() if v is not None and v > 0)
    wf = S.summary(wf_oos)
    sens = {name: S.summary(tr).get("avg_r_net") for name, tr in vs.items()}
    share = sum(1 for v in sens.values() if v is not None and v > 0) / len(sens)
    pbo = S.pbo_cscv(vs, lo, hi, protocol["pbo"]["blocks"])
    if pbo_rule(s, protocol) == "distribution":            # protocol v18: only strategies registered after its date
        dist = S.pbo_distribution(vs, lo, hi)
        pbo = dict(pbo, single=pbo["pbo"], pbo=dist["median"], distribution=dist, rule="median over the evaluation set")
    derivative = kind in ("futures", "options")
    groups = ("NIFTY", "BANKNIFTY") if derivative else ("top100", "next100")
    halves = {h: S.summary([t for t in base if t["half"] == h]).get("avg_r_net") for h in groups}
    if derivative:                            # few instruments: concentration is in single trades
        best = sorted(base, key=lambda t: -t["r_net"])[:5]
        top5 = ["%s %s" % (t["symbol"], t["signal_date"]) for t in best]
        wo = S.summary([t for t in base if t not in best]).get("avg_r_net")
        wo_gate, wo_name = g["without_top5_trades_avg_r_net_gt"], "without the 5 best trades"
    else:
        by_sym = {}
        for t in base:
            by_sym[t["symbol"]] = by_sym.get(t["symbol"], 0) + t["r_net"]
        top5 = sorted(by_sym, key=lambda k: -by_sym[k])[:5]
        wo = S.summary([t for t in base if t["symbol"] not in top5]).get("avg_r_net")
        wo_gate, wo_name = g["without_top5_symbols_avg_r_net_gt"], "without the 5 best stocks"
    dropped = [] if derivative else [t for t in run(s, ds, protocol, keep_suspect=True) if t.get("suspect")]
    suspect_info = {"trades_dropped": len(dropped), "their_avg_r_net": S.summary(dropped).get("avg_r_net"),
                    "avg_r_net_if_kept": S.summary(base + dropped).get("avg_r_net")}
    checks = [
        _check("bootstrap lower 5 %", "> 0", bs["lower"], (bs["lower"] or 0) > g["bootstrap_lower_gt"]),
        _check("costs x%s" % stress["cost_multiplier"], "avg net R > 0", s_cost.get("avg_r_net"),
               (s_cost.get("avg_r_net") or 0) > g["stress_avg_r_net_gt"]),
        _check("slippage %s bps" % stress["slippage_bps"], "avg net R > 0", s_slip.get("avg_r_net"),
               (s_slip.get("avg_r_net") or 0) > g["stress_avg_r_net_gt"]),
        _check("walk-forward out of sample", "avg net R > 0", wf.get("avg_r_net"),
               (wf.get("avg_r_net") or 0) > g["walk_forward_oos_avg_r_net_gt"]),
        _check("positive years (base rules)", ">= %d of %d" % (g["walk_forward_positive_folds_ge"], len(folds)),
               pos_folds, pos_folds >= g["walk_forward_positive_folds_ge"]),
        _check("parameter neighbours positive", ">= %.0f %%" % (g["sensitivity_positive_share_ge"] * 100),
               "%.0f %%" % (share * 100), share >= g["sensitivity_positive_share_ge"]),
        _check("PBO (CSCV)", ("<= %s" if pbo.get("rule") is None else "median of the evaluation set <= %s") % g["pbo_le"], pbo["pbo"],
               pbo["pbo"] is not None and pbo["pbo"] <= g["pbo_le"]) if pbo_gated(s, protocol) else
        dict(_check("PBO (CSCV)", "reported only (protocol v22)", pbo["pbo"], True), gate=False),
        _check("NIFTY and BANKNIFTY" if derivative else "both universe halves", "avg net R > 0", halves,
               all((v or 0) > 0 for v in halves.values())),
        _check(wo_name, "avg net R > 0", wo, (wo or 0) > wo_gate),
    ]
    verdict = "PASS" if all(c["pass"] for c in checks if c.get("gate", True)) else "FAIL"
    numbers = {"base": st, "bootstrap": bs, "stress_costs": s_cost, "stress_slippage": s_slip,
               "info_slippage_20bps": s_slip20, "walk_forward": {"chosen": chosen, "oos": wf, "base_by_year": folds,
                                                             "eligible_training_trades": eligible_counts},
               "sensitivity": sens, "pbo": pbo, "halves": halves, "top5_symbols": top5,
               "suspect_windows": suspect_info}
    ds.manifest.pop("unfilled_attempts", None)
    return base, numbers, checks, verdict, len(vs)


def development(strategy_id, root, reference=False, exp_path=X.PATH, status_path=registry.STATUS, revision=False,
                version=None):
    """revision: the same rules re-run on corrected data (protocol "data_revision"). Recorded under its own
    kind beside the original, and it never moves a status."""
    protocol, psha = load_protocol()
    s = registry.get(strategy_id, version)          # version: a revision re-runs THAT version's rules (batch 3)
    key = s.definition.key()
    cur = registry.status(strategy_id, status_path)
    if not reference and not revision and cur != "RESEARCH":
        raise ResearchError("%s is %s: the development stage runs once, from RESEARCH" % (strategy_id, cur))
    if reference and not revision and X.find(exp_path, kind="reference", strategy=key):
        raise ResearchError("%s already has its reference run" % key)
    ds = dataset(s.definition.kind, root, protocol, "development")
    trades, st, checks, verdict = judge_development(s, ds, protocol)
    passed = verdict == "PASS"
    path, sha = save_trades(root, "%s_development_%s" % (_fname(key), _dt.datetime.now().strftime("%Y%m%d%H%M%S")),
                            trades)
    kind_name = "revision_development" if revision else ("reference" if reference else "development")
    rec = X.append(kind_name, key,
                   {"fingerprint": s.definition.fingerprint(), "protocol_sha256": psha, "data": ds.manifest,
                    "engine_version": sim.ENGINE_VERSION,
                    "period": "development", "variants": 1, "verdict": verdict, "checks": checks, "metrics": st,
                    "trades_file": path, "trades_sha256": sha}, path=exp_path)
    notes = NOTES + (["Reference run of an already rejected strategy: its status does not change."] if reference else [])
    if revision:
        notes = notes + ["Data revision: the same rules on corrected data. Its status does not change."]
    rep = write_report(key, kind_name if revision else ("reference" if reference else "development"), verdict, checks, st,
                       notes, rec["id"])
    if not reference and not revision:
        _set_status(strategy_id, "BACKTESTED" if passed else "REJECTED",
                    "development stage %s (%s)" % (verdict, rec["id"]), rep, status_path)
    return rec, rep


def validation(strategy_id, root, exp_path=X.PATH, status_path=registry.STATUS, revision=False, version=None):
    protocol, psha = load_protocol()
    s = registry.get(strategy_id, version)
    key = s.definition.key()
    if not revision and registry.status(strategy_id, status_path) != "BACKTESTED":
        raise ResearchError("%s must be BACKTESTED to enter validation (it is %s)" %
                            (strategy_id, registry.status(strategy_id, status_path)))
    kind = s.definition.kind
    ds = dataset(kind, root, protocol, "development")
    base, numbers, checks, verdict, n_variants = judge_validation(s, ds, protocol, section(kind, protocol)[1].get(strategy_id))
    passed = verdict == "PASS"
    path, sha = save_trades(root, "%s_validation_%s" % (_fname(key), _dt.datetime.now().strftime("%Y%m%d%H%M%S")),
                            base)
    rec = X.append("revision_validation" if revision else "validation", key,
                   {"fingerprint": s.definition.fingerprint(), "protocol_sha256": psha, "engine_version": sim.ENGINE_VERSION,
                                        "data": ds.manifest, "period": "development", "variants": n_variants,
                                        "verdict": verdict, "checks": checks, "metrics": numbers,
                                        "trades_file": path, "trades_sha256": sha}, path=exp_path)
    notes = NOTES + ["%d variants were run for this strategy (the trials PBO accounts for)." % n_variants]
    if revision:
        notes = notes + ["Data revision: the same rules on corrected data. Its status does not change."]
    rep = write_report(key, "revision_validation" if revision else "validation", verdict, checks, numbers, notes, rec["id"])
    if not revision:
        _set_status(strategy_id, "VALIDATION" if passed else "REJECTED",
                    "validation stage %s (%s)" % (verdict, rec["id"]), rep, status_path)
    return rec, rep


def holdout(strategy_id, root, exp_path=X.PATH, status_path=registry.STATUS, git=None):
    """The single look at the holdout for this id@version."""
    protocol, psha = load_protocol()
    s = registry.get(strategy_id)
    key = s.definition.key()
    if registry.status(strategy_id, status_path) != "VALIDATION":
        raise ResearchError("%s must have passed validation (status VALIDATION) before its holdout; it is %s" %
                            (strategy_id, registry.status(strategy_id, status_path)))
    if X.find(exp_path, kind="holdout_opened", strategy=key):
        raise ResearchError("%s has already used its holdout: a new look needs a new version with new rules "
                            "(and then the holdout is no longer unseen for it)" % key)
    commit, dirty = git if git is not None else X.git_state()
    if dirty or not commit:
        raise ResearchError("commit every change before a holdout run, so the exact code is on record")
    validations = [rec for rec in X.read(exp_path)
                   if rec["strategy"] == key and rec["kind"] in ("validation", "revision_validation")]
    if not validations or any(validations[-1].get(k) != value for k, value in {
            "verdict": "PASS", "engine_version": sim.ENGINE_VERSION, "protocol_sha256": psha,
            "fingerprint": s.definition.fingerprint()}.items()):
        raise ResearchError("%s needs a passing validation with the current engine and protocol before its holdout" % key)
    X.append("holdout_opened", key, {"fingerprint": s.definition.fingerprint(), "protocol_sha256": psha,
                                     "engine_version": sim.ENGINE_VERSION, "validation_id": validations[-1]["id"]},
             path=exp_path, git=(commit, dirty))
    ds = dataset(s.definition.kind, root, protocol, "holdout")
    trades = run(s, ds, protocol)
    st = S.summary(trades)
    st["performance"] = S.performance(trades, *D.periods(protocol)["holdout"][:2])
    if "unfilled_attempts" in ds.manifest:
        st["unfilled_attempts"] = ds.manifest.pop("unfilled_attempts")
        st["stale_legs"] = sum(t.get("stale_legs", 0) for t in trades)
    g = section(s.definition.kind, protocol)[0]["holdout"]
    stressed = S.summary(S.recost(trades, g["cost_multiplier"]))
    mt = _min_trades(s.definition.kind, g)
    checks = [_check("trades", ">= %d" % mt, st["trades"], st["trades"] >= mt),
              _check("average net R", "> 0", st.get("avg_r_net"), (st.get("avg_r_net") or 0) > g["avg_r_net_gt"]),
              _check("costs x%s" % g["cost_multiplier"], "avg net R > 0", stressed.get("avg_r_net"),
                     (stressed.get("avg_r_net") or 0) > g["stressed_avg_r_net_gt"])]
    passed = all(c["pass"] for c in checks)
    verdict = "PASS" if passed else "FAIL"
    path, sha = save_trades(root, "%s_holdout" % _fname(key), trades)
    rec = X.append("holdout", key, {"fingerprint": s.definition.fingerprint(), "protocol_sha256": psha,
                                     "data": ds.manifest, "period": "holdout", "variants": 1, "verdict": verdict,
                                     "engine_version": sim.ENGINE_VERSION,
                                     "checks": checks, "metrics": {"base": st, "stressed": stressed},
                                     "trades_file": path, "trades_sha256": sha}, path=exp_path, git=(commit, dirty))
    rep = write_report(key, "holdout", verdict, checks, {"base": st, "stressed": stressed},
                       NOTES + ["PAPER_APPROVED allows paper trading only (Phase 6+). Live trading stays disabled."],
                       rec["id"])
    _set_status(strategy_id, "PAPER_APPROVED" if passed else "REJECTED", "holdout %s (%s)" % (verdict, rec["id"]),
                rep, status_path)
    return rec, rep


def revise(root, log=print, exp_path=X.PATH, status_path=registry.STATUS):
    """A revision: every strategy with a recorded development or reference run, same rules, on corrected data or a
    repaired engine. Validation only where the performance checks pass now, and only for strategies that went through
    the staged process (reference runs never had one). A strategy already revised on this exact data and engine is
    skipped. Statuses do not move. -> [{strategy, was, now, performance_now, was_validation, now_validation, ...}]"""
    recs = X.read(exp_path)
    out = []
    data_hashes_by_kind = {}
    for key in sorted({r["strategy"] for r in recs if r["kind"] in ("development", "reference")}):
        sid = key.split("@")[0]
        kinds = {r["kind"]: r for r in recs if r["strategy"] == key}
        first = kinds.get("revision_development") or kinds.get("development") or kinds.get("reference")
        reference = "development" not in kinds
        protocol, _ = load_protocol()
        ver = key.split("@")[1]
        kind = registry.get(sid, ver).definition.kind
        if kind not in data_hashes_by_kind:
            ds = dataset(kind, root, protocol, "development")
            data_hashes_by_kind[kind] = {k: v for k, v in ds.manifest.items() if k.endswith("sha256")}
        sha = data_hashes_by_kind[kind]
        done = [r for r in recs if r["strategy"] == key and r["kind"] in ("revision_development", "development", "reference") and
                {k: (r.get("data") or {}).get(k) for k in sha} == sha and r.get("engine_version", 1) == sim.ENGINE_VERSION]
        if done:
            log("%s already revised on this data and engine" % key)
            continue
        rec, _ = development(sid, root, reference=reference, exp_path=exp_path, status_path=status_path, revision=True,
                             version=ver)
        performance = all(c["pass"] for c in rec["checks"] if c["name"] not in ("no look-ahead", "no survivorship gap", "costs reconcile", "fills realistic"))
        row = {"strategy": key, "was": first["verdict"], "now": rec["verdict"], "performance_now": "PASS" if performance else "FAIL",
               "look_ahead": rec["metrics"]["look_ahead_audit"]["by_test"], "trades_was": first["metrics"].get("trades"),
               "trades_now": rec["metrics"].get("trades"), "avg_was": first["metrics"].get("avg_r_net"),
               "avg_now": rec["metrics"].get("avg_r_net"),
               "validation_was": (kinds.get("revision_validation") or kinds.get("validation") or {}).get("verdict"),
               "validation_now": None}
        if performance and not reference:
            vrec, _ = validation(sid, root, exp_path=exp_path, status_path=status_path, revision=True, version=ver)
            row["validation_now"] = vrec["verdict"]
            row["failed_now"] = [c["name"] for c in vrec["checks"] if not c["pass"]]
        out.append(row)
        log(json.dumps(row, default=str))
    return out


def not_testable(strategy_id, reason, exp_path=X.PATH):
    protocol, psha = load_protocol()
    key = registry.get(strategy_id).definition.key()
    if X.find(exp_path, kind="not_testable", strategy=key):
        return None
    return X.append("not_testable", key, {"protocol_sha256": psha, "reason": reason, "variants": 0},
                    path=exp_path)


# ---------------------------------------------------------------- leaderboard

def leaderboard(exp_path=X.PATH, status_path=registry.STATUS, out=ROOT / "research" / "LEADERBOARD.md"):
    rows = {}
    for r in X.read(exp_path):
        e = rows.setdefault(r["strategy"], {})
        e[r["kind"]] = r
    lines = ["# Leaderboard", "",
             "Built from research/experiments.jsonl (every run, hash-chained) and research/strategy_status.json. "
             "Development-period figures, net of modelled costs, universe liquid200 for cash stocks; the latest data "
             "revision where one exists. Not a forecast of profit.", "",
             "| strategy | status | stage reached | trades | avg net R | profit factor | max DD (R) | validation "
             "| holdout | runs |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    order = {"PAPER_ACTIVE": 0, "PAPER_APPROVED": 1, "VALIDATION": 2, "BACKTESTED": 3, "RESEARCH": 4,
             "SUSPENDED": 5, "REJECTED": 6, None: 7}
    table = []
    for key, e in rows.items():
        sid = key.split("@")[0]
        dev = e.get("revision_development") or e.get("development") or e.get("reference")
        m = (dev or {}).get("metrics", {})
        stage = "not testable" if "not_testable" in e else ("holdout" if "holdout" in e else
                ("validation" if "validation" in e else ("development" if dev else "-")))
        runs = sum(1 for r in X.read(exp_path) if r["strategy"] == key)
        st = registry.status(sid, status_path)
        table.append((order.get(st, 7), -(m.get("avg_r_net") or -9), key, st, stage, m.get("trades", "-"),
                      m.get("avg_r_net", "-"), m.get("profit_factor", "-"), m.get("max_drawdown_r", "-"),
                      (e.get("revision_validation") or e.get("validation") or {}).get("verdict", "-"),
                      (e.get("holdout") or {}).get("verdict", "-"),
                      runs))
    for row in sorted(table):
        lines.append("| %s |" % " | ".join(str(x) for x in row[2:]))
    lines.extend(["", "## Intraday research", "",
                  "A `not testable` stage in this daily leaderboard means the daily OHLC runner cannot test that "
                  "definition. The seven intraday candidates were evaluated separately on Kotak 5-minute history; "
                  "see [intraday_revision_B3.md](reports/intraday_revision_B3.md). The registered `vwap_reclaim`, "
                  "`intraday_mean_reversion`, `gap_and_go`, and `orb_15m` versions are all REJECTED. The "
                  "preregistered `gap_and_go` confirmatory result is in [gap_and_go_confirmatory.json]"
                  "(gap_and_go_confirmatory.json)."])
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(out)
