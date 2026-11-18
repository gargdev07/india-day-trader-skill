"""The gap_and_go@1 confirmatory test, exactly as pre-registered in research/PREREGISTRATION_GAP_AND_GO.md (E00335).

    python research/gap_and_go_confirm.py symbols [--out FILE]   # every liquid100_pit member the samples need (for the fetch)
    python research/gap_and_go_confirm.py run                    # samples A and B, ONCE, from a committed clean tree
    python research/gap_and_go_confirm.py forward                # the holdout F (sessions from 2026-11-17), re-run any time

`run` refuses a dirty tree and refuses to run twice (a `confirmatory` record for gap_and_go in research/experiments.jsonl).
Nothing here changes a status.
"""

import argparse
import copy
import dataclasses
import datetime as _dt
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from india_quant.broker.kotak import history as KH          # noqa: E402
from india_quant.intraday import research as RS              # noqa: E402
from india_quant.intraday import strategies as S             # noqa: E402
from india_quant.research import data as D                   # noqa: E402
from india_quant.research import experiments as E            # noqa: E402
from india_quant.research import stats as ST                 # noqa: E402
from india_quant.strategy import registry                    # noqa: E402

PREREG = REPO / "research" / "PREREGISTRATION_GAP_AND_GO.md"
PREREG_SHA = "cd698f70ae3056fc"                               # the first 16 hex of E00335's sha256
AMEND = REPO / "research" / "PREREGISTRATION_GAP_AND_GO_AMENDMENT_1.md"
AMEND_SHA = "b883fc33faead055"                                # E00337: adjusted previous close (A, B), quarantine
DATA_ROOT = REPO.parent / "qdata"
SEEN = set("AMBER APOLLO AXISBANK BAJFINANCE BFUTILITIE BHARTIARTL BLSPOLY BSE CUMMINSIND CUPID DIVISLAB ENRIN ETERNAL "
           "GODREJIND GROWW GVT&D HDFCBANK HINDALCO ICICIBANK IDEA IIFLCAPS INDHOTEL INDIGO INFY ITI JPL KALYANKJIL "
           "KOTAKBANK LAURUSLABS LT M&M MANAPPURAM MARUTI MCX MEESHO MONEYVIEW MSTCLTD NETWEB PAGEIND PAYTM PNB POLICYBZR "
           "POWERINDIA RELIANCE SBIN SHRIRAMFIN SSRETAIL TCS TDPOWERSYS V2RETAIL".split())
B_FROM, B_TO = _dt.date(2024, 11, 15), _dt.date(2026, 11, 13)
A_TO = _dt.date(2024, 11, 14)
F_FROM = _dt.date(2026, 11, 17)
A_EARLIEST_FETCH = _dt.date(2019, 7, 1)                      # nothing before qdata's history is asked for
BASE = {"gap_min_pct": 2.0, "target_r": 2.0, "last_entry": "11:00"}
GRID = [{"gap_min_pct": g, "target_r": t, "last_entry": e}
        for g in (1.5, 2.0, 2.5, 3.0) for t in (1.5, 2.0, 3.0) for e in ("10:30", "11:00", "12:00")]


# ---------------------------------------------------------------- the frozen rule and its variants

def variant_rule(params):
    """gap_and_go@1's library rule with these parameters (the base reproduces @1 exactly)."""
    obj = copy.copy(registry.get("gap_and_go", "1"))
    d = obj.definition
    p = dict(d.p, **params)
    obj.DEFINITION = dataclasses.replace(d, params=tuple(p.items()))

    def rule(c, prior, pp):
        prev = (pp.get("prev_close_by_date") or {}).get(c["start"].date())
        return S.registry_decision(obj, c, prior, prev)[0]
    return rule


# ---------------------------------------------------------------- the universe

def universe(root=DATA_ROOT, size=100):
    """liquid100_pit: {month first session: {symbol: rank}} and the NSE session calendar (protocol v21 rule, size 100)."""
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    t = pq.read_table(Path(root) / "processed" / "cash_eq_adjusted.parquet", columns=["date", "symbol", "close_raw", "volume"])
    funds = D.fund_units(root) or set()
    t = t.sort_by([("symbol", "ascending"), ("date", "ascending")])
    dates, syms = t["date"].to_pylist(), t["symbol"].to_pylist()
    cr = t["close_raw"].to_pylist()
    vol = pc.fill_null(t["volume"], 0).to_pylist()
    raw = {}
    for d, s, c, v in zip(dates, syms, cr, vol):
        if s in funds or c is None:
            continue
        x = raw.setdefault(s, ([], [], []))
        x[0].append(d)
        x[1].append(c)
        x[2].append(c * v)
    calendar = sorted(set(dates))
    return D.liquid_universe(raw, calendar, size=size, lookback=63, min_price=50.0), calendar


def members_between(u, a, b, exclude=()):
    out = set()
    for m, mem in u.items():
        if a.replace(day=1) <= m <= b:
            out |= set(mem)
    return sorted(out - set(exclude))


# ---------------------------------------------------------------- trades in the protocol's schema

def to_trade(t, sym, rank):
    risk = t["entry"] - t["stop"]
    planned = risk * t["qty"]
    gross = t["gross_r"] * planned
    return {"symbol": sym, "rank": rank, "signal_date": t["date"], "entry_date": t["date"], "exit_date": t["date"],
            "entry": t["entry"], "exit": t["exit"], "exit_why": t["exit_reason"], "shares": t["qty"], "risk": risk,
            "r": round(t["gross_r"], 4), "r_net": round(t["net_r"], 4), "gross": round(gross, 2), "costs": t["costs"],
            "net": round(gross - t["costs"], 2)}


def run_variant(params, data, u, prev, a, b, exclude=(), slip_bps=3.0):
    """Trades of one variant over [a, b], counted only on days the stock is a liquid100_pit member."""
    rule = variant_rule(params)
    out = []
    for sym, days in sorted(data.items()):
        if sym in exclude:
            continue
        pp = {"timeframe": "5m", "prev_close_by_date": prev.get(sym, {})}
        for d, bars in sorted(days.items()):
            if not a <= d <= b:
                continue
            rank = D.membership(u, d).get(sym)
            if rank is None:
                continue
            t = RS.simulate_day(rule, pp, bars, slip_bps=slip_bps, **RS.PREREG_E00335)   # as pre-registered
            if t and "skipped" not in t:
                out.append(to_trade(t, sym, rank))
    return out


def coverage(u, data, a, b, exclude=()):
    need = have = 0
    for m, mem in u.items():
        if not a.replace(day=1) <= m <= b:
            continue
        for s in mem:
            if s in exclude:
                continue
            need += 1
            days = data.get(s) or {}
            if any(d.year == m.year and d.month == m.month for d in days):
                have += 1
    return round(have / need, 4) if need else 0.0


def half_years(trades):
    hy = {}
    for t in trades:
        d = t["signal_date"]
        hy.setdefault("%dH%d" % (d.year, 1 if d.month <= 6 else 2), []).append(t["r_net"])
    return {k: round(sum(v) / len(v), 4) for k, v in sorted(hy.items())}


def evaluate(data, u, prev, a, b, exclude=()):
    """Every pre-registered gate on one sample. -> the document."""
    base = run_variant(BASE, data, u, prev, a, b, exclude)
    s = ST.summary(base) if base else {"trades": 0}
    n = s.get("trades", 0)
    avg = s.get("avg_r_net")
    boot = ST.block_bootstrap(base) if base else {"lower": None}
    stress = ST.recost(run_variant(BASE, data, u, prev, a, b, exclude, slip_bps=10.0), 2.0)
    stress_avg = ST.mean([t["r_net"] for t in stress]) if stress else None
    hy = half_years(base)
    hy_pos = sum(1 for v in hy.values() if v > 0) / len(hy) if hy else 0.0
    top = [t for t in base if t["rank"] <= 50]
    bot = [t for t in base if t["rank"] > 50]
    by_sym = {}
    for t in base:
        by_sym[t["symbol"]] = by_sym.get(t["symbol"], 0.0) + t["r_net"]
    top5 = set(sorted(by_sym, key=by_sym.get, reverse=True)[:5])
    wo = [t["r_net"] for t in base if t["symbol"] not in top5]
    variants = {json.dumps(v, sort_keys=True): run_variant(v, data, u, prev, a, b, exclude) for v in GRID}
    pbo = ST.pbo_distribution(variants, a, b) if n else {"median": None}
    sens = sum(1 for v in variants.values() if v and ST.mean([t["r_net"] for t in v]) > 0) / len(variants)
    cov = coverage(u, data, a, b, exclude)
    gates = [
        ("1 trades >= 200", n, n >= 200),
        ("1 avg net R > 0", avg, (avg or 0) > 0),
        ("1 profit factor >= 1.1", s.get("profit_factor"), (s.get("profit_factor") or 0) >= 1.1),
        ("2 bootstrap lower 5% > 0", boot.get("lower"), (boot.get("lower") or 0) > 0),
        ("3 stress (costs x2, 10 bps) avg net R > 0", stress_avg, (stress_avg or 0) > 0),
        ("4 half-years positive >= 60%", round(hy_pos, 3), hy_pos >= 0.6),
        ("5 universe ranks 1-50 avg net R > 0", ST.mean([t["r_net"] for t in top]) if top else None,
         bool(top) and ST.mean([t["r_net"] for t in top]) > 0),
        ("5 universe ranks 51-100 avg net R > 0", ST.mean([t["r_net"] for t in bot]) if bot else None,
         bool(bot) and ST.mean([t["r_net"] for t in bot]) > 0),
        ("6 without top-5 symbols avg net R > 0", ST.mean(wo) if wo else None, bool(wo) and ST.mean(wo) > 0),
        ("7 PBO median <= 0.3", pbo.get("median"), pbo.get("median") is not None and pbo["median"] <= 0.3),
        ("8 variants positive >= 70%", round(sens, 3), sens >= 0.7),
        ("9 coverage >= 90% of stock-months", cov, cov >= 0.9),
    ]
    passed = all(g[2] for g in gates)
    verdict = "INCONCLUSIVE" if cov < 0.9 else ("PASS" if passed else "FAIL")
    return {"period": [str(a), str(b)], "excluded_symbols": sorted(exclude), "summary": s, "bootstrap": boot,
            "half_years": hy, "pbo": pbo, "variants_positive_share": round(sens, 3), "coverage": cov,
            "gates": [{"gate": g, "value": v, "pass": bool(p)} for g, v, p in gates], "verdict": verdict}


# ---------------------------------------------------------------- commands

def _check_prereg():
    sha = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    if not sha.startswith(PREREG_SHA):
        raise SystemExit("the pre-registration changed since E00335 (sha %s): refusing" % sha[:16])
    sha = hashlib.sha256(AMEND.read_bytes()).hexdigest()
    if not sha.startswith(AMEND_SHA):
        raise SystemExit("amendment 1 changed since E00337 (sha %s): refusing" % sha[:16])


def _load(symbols, column, store=KH.DEFAULT_HOME):
    """Amendment 1 (E00337): stored Kotak bars are adjusted, so samples A and B take qdata's adjusted close ("close");
    sample F, fetched the day after each session, the as-traded close ("close_raw"). Quarantined days are left out."""
    data, problems = KH.load_days(store, symbols, quarantine=True)
    quarantined = problems.pop("_quarantined", {})
    return data, problems, RS.previous_closes_by_date(list(data), DATA_ROOT, column=column), quarantined


def cmd_symbols(a):
    u, cal = universe()
    syms = sorted(set(members_between(u, A_EARLIEST_FETCH, A_TO)) | set(members_between(u, B_FROM, B_TO, SEEN)) |
                  set(members_between(u, F_FROM, cal[-1])))
    text = "\n".join(syms) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    print("%d liquid100_pit members needed (sample A from %s, B without the 50 seen, F)%s" % (
        len(syms), A_EARLIEST_FETCH, ("; written to %s" % a.out) if a.out else ""))
    return 0


def cmd_run(a):
    _check_prereg()
    commit, dirty = E.git_state()
    if dirty and not a.allow_dirty:
        raise SystemExit("the tree is dirty: the confirmatory run happens once, from a committed clean tree")
    if E.find(kind="confirmatory", strategy="gap_and_go"):
        raise SystemExit("gap_and_go's confirmatory run is already recorded: it runs once")
    u, cal = universe()
    syms = sorted(set(members_between(u, A_EARLIEST_FETCH, A_TO)) | set(members_between(u, B_FROM, B_TO, SEEN)))
    data, problems, prev, quarantined = _load(syms, "close")
    days = sorted({d for v in data.values() for d in v if d <= A_TO})
    a_from = days[0] if days else None
    a_ok = a_from is not None and (A_TO - a_from).days >= 365
    out = {"strategy": "gap_and_go@1", "preregistration": "research/PREREGISTRATION_GAP_AND_GO.md (E00335), amendment 1 (E00337)",
           "previous_close": "qdata adjusted close (amendment 1)",
           "quarantined_stock_days": sum(quarantined.values()), "quarantined_by_symbol": quarantined,
           "kotak_first_date_before_B": str(a_from) if a_from else None, "missing_symbols": sorted(problems)}
    out["A"] = evaluate(data, u, prev, a_from, A_TO) if a_ok else {"verdict": "UNAVAILABLE",
                                                                    "reason": "under 12 months of Kotak bars before 2024-11-15"}
    out["B"] = evaluate(data, u, prev, B_FROM, B_TO, SEEN)
    if a_ok:
        b_avg = out["B"]["summary"].get("avg_r_net")
        out["B"]["gate_10_secondary_avg_net_r_gt_0"] = bool(b_avg and b_avg > 0)
        primary = out["A"]["verdict"]
        out["verdict"] = primary if primary != "PASS" else ("PASS" if out["B"]["gate_10_secondary_avg_net_r_gt_0"] else "FAIL")
    else:
        out["verdict"] = out["B"]["verdict"]
    path = REPO / "research" / "gap_and_go_confirmatory.json"
    path.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    if not a.allow_dirty:
        rec = E.append("confirmatory", "gap_and_go", {"version": "1", "verdict": out["verdict"],
                       "A": out["A"]["verdict"], "B": out["B"]["verdict"], "result_file": str(path.relative_to(REPO)),
                       "result_sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        print("recorded %s" % rec["id"])
    print(json.dumps({k: (v["verdict"] if isinstance(v, dict) and "verdict" in v else v) for k, v in out.items()}, indent=1, default=str))
    return 0


def cmd_forward(a):
    _check_prereg()
    u, cal = universe()
    syms = members_between(u, F_FROM, cal[-1])
    data, problems, prev, quarantined = _load(syms, "close_raw")
    trades = run_variant(BASE, data, u, prev, F_FROM, _dt.date(2099, 12, 31))
    n = len(trades)
    avg = ST.mean([t["r_net"] for t in trades]) if n else None
    st = ST.mean([t["r_net"] for t in ST.recost(trades, 1.5)]) if n else None
    verdict = ("PENDING: %d of 30 trades" % n if n < 30 else
               "PASS" if (avg or 0) > 0 and (st or 0) > 0 else "FAIL")
    out = {"from": str(F_FROM), "trades": n, "avg_r_net": avg, "avg_r_net_costs_x1_5": st, "verdict": verdict,
           "missing_symbols": sorted(problems)}
    print(json.dumps(out, indent=1, default=str))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["symbols", "run", "forward"])
    ap.add_argument("--out")
    ap.add_argument("--allow-dirty", action="store_true", help="tests only: no registry record is written")
    a = ap.parse_args(argv)
    return {"symbols": cmd_symbols, "run": cmd_run, "forward": cmd_forward}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
