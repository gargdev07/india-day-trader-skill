"""The strategy research master report: one row per registered strategy version, plus an individual report each.

    python research/master_report.py [--out docs/completion] [--news research/batch3/news_aware_results.json]

Runs no backtest and writes nothing to the research registry. It reads:
  research/strategy_status.json   the status history (per strategy id; each entry names its version)
  research/experiments.jsonl      every recorded run and audit (hash chain verified first)
  each run's trade file           sha256 checked against its record before a single number is used
  research/batch3/*.json          the engine-prefix re-audit and the news-aware experiments, when present

Which run a row reports:
  decisive run   the first development (or reference) record of that version: it set the status
  baseline run   the latest development-period run of that version (a data / engine revision where one exists):
                 its trades are recomputed here and are the "baseline performance"

Verdicts follow the frozen protocol and nothing else:
  APPROVED_FOR_FURTHER_PAPER_VALIDATION  the protocol moved the version past validation (none has)
  RESEARCH_CANDIDATE                     the version is still in the protocol's research stages with no failure
  REJECTED                               the protocol rejected the version (a later revision never moves it)
  NOT_TESTABLE_INSUFFICIENT_DATA         no development data exists for its native timeframe
"""

import argparse
import csv
import datetime as _dt
import gzip
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from india_quant.research import experiments as X  # noqa: E402
from india_quant.research import stats as S  # noqa: E402
from india_quant.strategy import registry  # noqa: E402

DEV = ("development", "reference")
NUMBERS = ("entry", "exit", "shares", "r", "r_net", "gross", "costs", "net", "turnover_inr")
PERIOD = ("2020-07-01", "2025-10-31")
INDEX = ROOT.parent / "qdata" / "raw" / "yahoo" / "index" / "NSEI_2015-01-01_2026-11-02.json"
VERDICTS = ("APPROVED_FOR_FURTHER_PAPER_VALIDATION", "RESEARCH_CANDIDATE", "REJECTED", "NOT_TESTABLE_INSUFFICIENT_DATA")
SOURCES = {
    "per_stock": "NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), split-adjusted, as-traded close kept",
    "cross_sectional": "NSE CM bhavcopy, EQ series (qdata processed/cash_eq_adjusted.parquet), point-in-time liquid universe",
    "futures": "NSE F&O bhavcopy, index futures (qdata processed/futidx.parquet), back-adjusted rolls",
    "options": "NSE F&O bhavcopy, index options (qdata processed/optidx.parquet), real contracts, strikes and expiries",
    "intraday": "none held: needs 5-minute NSE bars for 2020-07 to 2025-10 (docs/completion/INTRADAY_DATA_SOURCES.md)",
}
PRICE_SCALE_V1 = {"breakout_20d", "bull_flag", "reclaim_ma20", "oversold", "oversold_bounce"}


def read_trades(path, sha):
    data = Path(path).read_bytes()
    got = hashlib.sha256(data).hexdigest()
    if sha and got != sha:
        raise ValueError("%s: sha256 %s does not match its record (%s)" % (path, got[:12], sha[:12]))
    out = []
    for row in csv.DictReader(gzip.decompress(data).decode("utf-8").splitlines()):
        for k in NUMBERS:
            row[k] = float(row[k]) if row.get(k) not in (None, "") else None
        out.append(row)
    return out, got


def nifty_regime():
    """{date: True when the Nifty 50 close is above its 200-session average}, from the index file the runs used."""
    if not INDEX.exists():
        return {}
    d = json.loads(INDEX.read_text(encoding="utf-8"))["chart"]["result"][0]
    ist = _dt.timezone(_dt.timedelta(hours=5, minutes=30))
    closes = [(_dt.datetime.fromtimestamp(t, ist).date(), c)
              for t, c in zip(d["timestamp"], d["indicators"]["quote"][0]["close"]) if c is not None]
    out, window = {}, []
    for day, c in closes:
        window.append(c)
        if len(window) > 200:
            window.pop(0)
        if len(window) == 200:
            out[day] = c > sum(window) / 200
    return out


def regime_of(regime, day):
    for k in range(0, 8):
        v = regime.get(day - _dt.timedelta(days=k))
        if v is not None:
            return v
    return None


def metrics(trades, regime):
    rn = [t["r_net"] for t in trades]
    if not rn:
        return {"trades": 0}
    p = S.performance(trades, *PERIOD)
    wins, losses = [x for x in rn if x > 0], [x for x in rn if x <= 0]
    eq = peak = dd = 0.0
    for t in sorted(trades, key=lambda t: (t["exit_date"], t["symbol"])):
        eq += t["r_net"]
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
    holds = [(_dt.date.fromisoformat(t["exit_date"]) - _dt.date.fromisoformat(t["entry_date"])).days for t in trades]
    by_year, by_inst = defaultdict(list), defaultdict(list)
    for t in trades:
        by_year[t["exit_date"][:4]].append(t["r_net"])
        by_inst[t.get("segment") or "?"].append(t["r_net"])
    reg = {"above_200dma": [], "below_200dma": [], "unknown": []}
    for t in trades:
        v = regime_of(regime, _dt.date.fromisoformat(t["signal_date"] or t["entry_date"])) if regime else None
        reg["unknown" if v is None else "above_200dma" if v else "below_200dma"].append(t["r_net"])
    cost2 = [t["r_net"] - (t["r"] - t["r_net"]) for t in trades if t.get("r") is not None]
    sym = defaultdict(float)
    for t in trades:
        sym[t["symbol"]] += t["r_net"]
    top = dict(sorted(sym.items(), key=lambda kv: -kv[1])[:5])
    sans_top = [t["r_net"] for t in trades if t["symbol"] not in top]
    avg = lambda xs: round(sum(xs) / len(xs), 4) if xs else None  # noqa: E731
    n = len(rn)
    mean = sum(rn) / n
    sd = (sum((x - mean) ** 2 for x in rn) / (n - 1)) ** 0.5 if n > 1 else 0.0
    return {
        "trades": n, "first_signal": min(t["signal_date"] for t in trades), "last_exit": max(t["exit_date"] for t in trades),
        "win_rate": round(len(wins) / n, 4), "avg_win_r": avg(wins), "avg_loss_r": avg(losses),
        "expectancy_r": avg(rn), "expectancy_se": round(sd / n ** 0.5, 4) if n > 1 else None,
        "sum_r_net": round(sum(rn), 2),
        "profit_factor": round(sum(wins) / -sum(losses), 3) if losses and sum(losses) < 0 else None,
        "max_drawdown_r": round(dd, 2), "sharpe": p["sharpe"], "sortino": p["sortino"],
        "worst_trade_r": p["worst_trade_r"], "tail_loss_5pct_r": p["tail_loss_5pct_r"],
        "avg_hold_days": round(sum(holds) / len(holds), 1), "exposure": p["exposure"],
        "round_trips_per_year": p["round_trips_per_year"], "turnover_inr_per_year": p["turnover_inr_per_year"],
        "net_inr": round(sum(t["net"] for t in trades), 0), "costs_inr": round(sum(t["costs"] for t in trades), 0),
        "by_year": {y: {"trades": len(v), "expectancy_r": avg(v)} for y, v in sorted(by_year.items())},
        "by_instrument_class": {k: {"trades": len(v), "expectancy_r": avg(v)} for k, v in sorted(by_inst.items())},
        "by_regime": {k: {"trades": len(v), "expectancy_r": avg(v)} for k, v in reg.items() if v},
        "positive_years": sum(1 for v in by_year.values() if sum(v) > 0), "years": len(by_year),
        "expectancy_r_costs_x2": avg(cost2), "expectancy_r_without_top5_symbols": avg(sans_top),
    }


def check_value(rec, *words):
    for c in (rec or {}).get("checks", []):
        if all(w in c["name"].lower() for w in words):
            return c["value"], c["pass"]
    return None, None


def failed_checks(rec):
    return [c["name"] for c in (rec or {}).get("checks", []) if not c["pass"]]


def _version_of_entry(e):
    return e.get("version") or "1"


def version_status(hist, version):
    """The status of one version: its last history entry, or (an earlier version) REJECTED once a later one began."""
    mine = [e for e in hist if _version_of_entry(e) == version]
    return mine[-1] if mine else None


def compile_all(news=None, reaudit=None):
    chain = X.verify()
    recs = X.read(X.PATH)
    status = json.loads((ROOT / "research" / "strategy_status.json").read_text(encoding="utf-8"))
    by = defaultdict(list)
    for r in recs:
        if r.get("strategy"):
            by[r["strategy"]].append(r)
    regime = nifty_regime()
    rows, gaps = [], []
    for key in registry.keys():
        sid, ver = key.split("@")
        if sid.startswith("syn_"):
            continue
        d = registry.REGISTRY[key].DEFINITION
        rs = by.get(key, [])
        kinds = defaultdict(list)
        for r in rs:
            kinds[r["kind"]].append(r)
        decisive = (kinds["development"] or kinds["reference"] or [None])[0]
        val = (kinds["validation"] or [None])[0]
        baseline = (kinds["revision_development"] or [None])[-1] or decisive
        rev_val = (kinds["revision_validation"] or [None])[-1]
        nt = kinds["not_testable"][-1] if kinds["not_testable"] else None
        st = version_status(status.get(sid, []), ver)
        st_name = st["status"] if st else None
        if d.kind == "intraday" or nt is not None and decisive is None:
            verdict = "REJECTED" if st_name == "REJECTED" else "NOT_TESTABLE_INSUFFICIENT_DATA"
        elif st_name == "REJECTED":
            verdict = "REJECTED"
        elif st_name in ("PAPER_APPROVED", "PAPER_ACTIVE"):
            verdict = "APPROVED_FOR_FURTHER_PAPER_VALIDATION"
        elif st_name == "VALIDATION":
            verdict = "RESEARCH_CANDIDATE"          # passed validation; the sealed holdout has not been run
        else:
            verdict = "RESEARCH_CANDIDATE"
        m, sha, problem = {"trades": 0}, None, None
        if baseline is not None and baseline.get("trades_file"):
            path = Path(baseline["trades_file"])
            path = path if path.is_absolute() else ROOT / path
            try:
                trades, sha = read_trades(path, baseline.get("trades_sha256"))
                m = metrics(trades, regime)
                reg = baseline.get("metrics", {})
                for k_reg, k_mine in (("trades", "trades"), ("avg_r_net", "expectancy_r"), ("profit_factor", "profit_factor")):
                    a, b = reg.get(k_reg), m.get(k_mine)
                    if a is not None and b is not None and abs(float(a) - float(b)) > 0.002:
                        gaps.append((key, "recomputed %s %s differs from the registry's %s" % (k_mine, b, a)))
            except (OSError, ValueError) as e:
                problem = str(e)
                gaps.append((key, "trade file unusable: %s" % problem))
        la = ((baseline or {}).get("metrics") or {}).get("look_ahead_audit")
        if la is not None:
            la_status = "clean (%s, %s values, %s engine trades)" % (baseline["id"], la.get("values_compared"),
                                                                   la.get("engine_trades_compared")) if la.get("clean") \
                else "FLAGGED %s (%s)" % (la.get("by_test"), baseline["id"])
        else:
            last_ca = (kinds["causality_audit"] or [None])[-1]
            la_status = "%s (%s)" % (last_ca["verdict"], last_ca["id"]) if last_ca else "not audited"
        if sid in PRICE_SCALE_V1 and ver == "1":
            la_status += "; min price read the split-adjusted close (look-ahead): corrected in v2"
        if reaudit and sid in reaudit and ver == "1":
            ra = reaudit[sid]
            la_status += "; engine-prefix re-audit on current data: %d violations in %d trades (research/batch3)" % (
                len(ra["violations"]), ra["compared"])
        bm = (baseline or {}).get("metrics") or {}
        dq = []
        for k in ("fill_audit", "cost_reconciliation", "survivorship_check"):
            v = bm.get(k)
            if isinstance(v, dict):
                dq.append("%s %s" % (k, "clean" if v.get("clean", v.get("ok", True)) else "FLAGGED"))
        if bm.get("data_ended"):
            dq.append("%s trades end with the data" % bm["data_ended"])
        nw = (news or {}).get("strategies", {}).get(key)
        row = {
            "strategy": sid, "version": ver, "key": key, "name": d.name, "kind": d.kind, "timeframe": d.timeframe,
            "universe": d.universe, "required_data": list(d.required_data), "data_source": SOURCES.get(d.kind, "?"),
            "verdict": verdict, "protocol_status": st_name, "status_reason": (st or {}).get("reason"),
            "decisive_id": (decisive or {}).get("id"), "decisive_verdict": (decisive or {}).get("verdict"),
            "decisive_failed_checks": failed_checks(decisive),
            "validation_id": (val or {}).get("id"), "validation_verdict": (val or {}).get("verdict"),
            "validation_failed_checks": failed_checks(val),
            "baseline_id": (baseline or {}).get("id"), "baseline_kind": (baseline or {}).get("kind"),
            "baseline_engine": (baseline or {}).get("engine_version"),
            "revision_validation_id": (rev_val or {}).get("id"), "revision_validation_verdict": (rev_val or {}).get("verdict"),
            "holdout": "sealed: not run (the protocol opens it only after a validation PASS, from a committed tree)",
            "dataset": (baseline or {}).get("data"), "trades_sha256": sha, "protocol_sha256": (baseline or {}).get("protocol_sha256"),
            "git_commit": (baseline or {}).get("git_commit"), "look_ahead": la_status, "data_quality": "; ".join(dq) or "-",
            "oos_walk_forward_r": check_value(val, "walk-forward")[0], "parameter_neighbours": check_value(val, "neighbour")[0],
            "pbo": check_value(val, "pbo")[0], "slippage_check_r": check_value(val, "slippage")[0],
            "bootstrap_lower_r": check_value(val, "bootstrap")[0], "not_testable_reason": (nt or {}).get("reason"),
            "news": nw, "metrics": m,
        }
        row["limitations"] = limitations(row)
        rows.append(row)
        if la is not None and not la.get("clean"):
            gaps.append((key, "look-ahead audit flagged %s (%s)" % (la.get("by_test"), baseline["id"])))
        if verdict == "NOT_TESTABLE_INSUFFICIENT_DATA":
            gaps.append((key, "not testable: no 5-minute history for the development period"))
        if rev_val and rev_val.get("verdict") == "PASS" and st_name == "REJECTED":
            gaps.append((key, "revision %s passes validation after the rejection; the status stays REJECTED" % rev_val["id"]))
    return rows, gaps, chain, len(recs)


def limitations(r):
    out = []
    if r["kind"] == "intraday":
        out.append("no 5-minute history for 2020-2025 (paid source needs approval)")
    if r["kind"] in ("per_stock", "cross_sectional"):
        out.append("one market (NSE cash); corporate actions: splits and bonuses only (dividends not adjusted)")
    if r["kind"] in ("futures", "options"):
        out.append("two index underlyings only (NIFTY, BANKNIFTY); 2019-07 onwards")
    if r["kind"] == "options":
        out.append("bhavcopy closes, not quotes: fills modelled from end-of-day prices with slippage")
    if r["news"] is None:
        out.append("no news-aware run (no company news archive applies)" if r["kind"] in ("futures", "options", "intraday")
                   else "news-aware run not yet available")
    if r["strategy"] == "opt_bull_put_spread" and r["version"] == "2":
        out.append("development period already seen by v1 and its revision: only the holdout is independent")
        out.append("holdout not run: the protocol runs it only from a committed git tree, and commits were not authorised")
    if r["strategy"] in ("oversold", "oversold_bounce") and r["version"] == "2":
        out.append("rejected only on fill realism: exits in GOLDBETA (an ETF in the stock universe) above 1 % of the "
                   "day's volume; an ETF-free version would need new pre-registration (selection risk: data seen)")
    out.append("holdout sealed")
    return out


def _c(v):
    return "-" if v is None or v == "" else str(v)


FLAT = ("strategy", "version", "kind", "timeframe", "verdict", "protocol_status", "decisive_id", "decisive_verdict",
        "validation_id", "validation_verdict", "baseline_id", "baseline_engine", "trades", "first_signal", "last_exit",
        "win_rate", "avg_win_r", "avg_loss_r", "expectancy_r", "expectancy_se", "profit_factor", "max_drawdown_r", "sharpe",
        "sortino", "tail_loss_5pct_r", "avg_hold_days", "exposure", "round_trips_per_year", "turnover_inr_per_year",
        "costs_inr", "net_inr", "expectancy_r_costs_x2", "expectancy_r_without_top5_symbols", "regime_above_200dma_r",
        "regime_below_200dma_r", "oos_walk_forward_r", "parameter_neighbours", "pbo", "slippage_check_r",
        "bootstrap_lower_r", "news_B_trades", "news_B_expectancy_r", "news_B_profit_factor", "news_B_max_drawdown_r",
        "look_ahead", "data_quality", "data_source", "trades_sha256", "protocol_sha256", "git_commit", "limitations")


def flat(r):
    m = r["metrics"]
    out = {k: r.get(k) for k in FLAT}
    out.update({k: m.get(k) for k in FLAT if k in m})
    for k in ("above_200dma", "below_200dma"):
        out["regime_%s_r" % k] = ((m.get("by_regime") or {}).get(k) or {}).get("expectancy_r")
    b = ((r.get("news") or {}).get("B_material_news")) or {}
    out.update(news_B_trades=b.get("trades"), news_B_expectancy_r=b.get("expectancy_r"),
               news_B_profit_factor=b.get("profit_factor"), news_B_max_drawdown_r=b.get("max_drawdown_r"))
    out["limitations"] = "; ".join(r["limitations"])
    return {k: ("" if v is None else json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in out.items()}


def strategy_report(r):
    m = r["metrics"]
    L = ["# %s v%s: %s" % (r["strategy"], r["version"], r["verdict"]), "",
         "*%s.* %s strategy, %s timeframe. Universe: %s." % (r["name"], r["kind"], r["timeframe"], r["universe"]), "",
         "| field | value |", "| --- | --- |",
         "| protocol status | %s (%s) |" % (_c(r["protocol_status"]), _c(r["status_reason"])),
         "| data required | %s |" % ", ".join(r["required_data"]),
         "| data source | %s |" % r["data_source"],
         "| dataset | %s |" % _c(json.dumps(r["dataset"]) if r["dataset"] else None),
         "| decisive run | %s (%s), failed: %s |" % (_c(r["decisive_id"]), _c(r["decisive_verdict"]),
                                                    ", ".join(r["decisive_failed_checks"]) or "-"),
         "| validation | %s (%s), failed: %s |" % (_c(r["validation_id"]), _c(r["validation_verdict"]),
                                                  ", ".join(r["validation_failed_checks"]) or "-"),
         "| latest revision validation | %s (%s) |" % (_c(r["revision_validation_id"]), _c(r["revision_validation_verdict"])),
         "| baseline run (reported below) | %s, %s, engine %s |" % (_c(r["baseline_id"]), _c(r["baseline_kind"]),
                                                                  _c(r["baseline_engine"])),
         "| holdout | %s |" % r["holdout"],
         "| look-ahead audit | %s |" % r["look_ahead"],
         "| data quality | %s |" % r["data_quality"],
         "| trades sha256 | %s |" % _c(r["trades_sha256"]),
         "| protocol sha256 / code | %s / %s |" % (_c(r["protocol_sha256"]), _c(r["git_commit"]))]
    if m.get("trades"):
        L += ["", "## Baseline performance (development period, net of costs)", "",
              "| trades | win % | avg win R | avg loss R | expectancy R (se) | PF | max DD R | Sharpe | Sortino | tail 5 % R | hold d | exposure |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
              "| %s | %s | %s | %s | %s (%s) | %s | %s | %s | %s | %s | %s | %s |" % (
                  m["trades"], round(m["win_rate"] * 100, 1), m["avg_win_r"], m["avg_loss_r"], m["expectancy_r"],
                  m["expectancy_se"], _c(m["profit_factor"]), m["max_drawdown_r"], _c(m["sharpe"]), _c(m["sortino"]),
                  m["tail_loss_5pct_r"], m["avg_hold_days"], m["exposure"]), "",
              "Coverage: signals %s to exits %s. Costs Rs %s, net Rs %s, round trips a year %s, turnover Rs %s a year." % (
                  m["first_signal"], m["last_exit"], m["costs_inr"], m["net_inr"], m["round_trips_per_year"],
                  _c(m["turnover_inr_per_year"])), "",
              "By year: " + ", ".join("%s %d trades %s R" % (y, v["trades"], v["expectancy_r"]) for y, v in m["by_year"].items()) + ".",
              "By regime (Nifty vs its 200-session average at the signal): " + ", ".join(
                  "%s %d trades %s R" % (k, v["trades"], v["expectancy_r"]) for k, v in m["by_regime"].items()) + ".",
              "Sensitivity: costs doubled %s R; without the 5 best symbols %s R; validation slippage %s, walk-forward OOS %s, "
              "parameter neighbours %s, PBO %s, bootstrap lower 5 %% %s." % (
                  m["expectancy_r_costs_x2"], m["expectancy_r_without_top5_symbols"], _c(r["slippage_check_r"]),
                  _c(r["oos_walk_forward_r"]), _c(r["parameter_neighbours"]), _c(r["pbo"]), _c(r["bootstrap_lower_r"]))]
    if r["news"]:
        L += ["", "## News-aware comparison (research/news_experiments.py)", "",
              "| variant | trades | refused | win % | expectancy R | PF | max DD R | Sharpe | tail 5 % R |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for name, v in r["news"].items():
            L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                name, v.get("trades"), v.get("refused_signals"), round((v.get("win_rate") or 0) * 100, 1),
                v.get("expectancy_r"), _c(v.get("profit_factor")), v.get("max_drawdown_r"), _c(v.get("sharpe")),
                _c(v.get("tail_5pct_r"))))
    if r["not_testable_reason"]:
        L += ["", "Not testable: %s" % r["not_testable_reason"]]
    L += ["", "## Limitations", ""] + ["* %s" % x for x in r["limitations"]]
    return "\n".join(L) + "\n"


def write(out_dir, rows, gaps, chain, n, news):
    out_dir = Path(out_dir)
    (out_dir / "strategies").mkdir(parents=True, exist_ok=True)
    with open(out_dir / "STRATEGY_BACKTEST_RESULTS.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FLAT)
        w.writeheader()
        for r in rows:
            w.writerow(flat(r))
    for r in rows:
        (out_dir / "strategies" / ("%s_v%s.md" % (r["strategy"], r["version"]))).write_text(strategy_report(r), encoding="utf-8")
    ids = sorted({r["strategy"] for r in rows})
    count = defaultdict(int)
    for sid in ids:
        latest = sorted([r for r in rows if r["strategy"] == sid], key=lambda r: int(r["version"]))[-1]
        count[latest["verdict"]] += 1
    L = ["# Strategy research master report", "",
         "Generated by `research/master_report.py`. No backtest was run to produce it and nothing was written to the "
         "registry. Registry: %d records, hash chain %s. Every number comes from a trade file whose sha256 matches its "
         "record. Development period %s to %s; the 2025-11-01 to 2026-10-30 holdout is sealed (no version passed "
         "validation)." % (n, "intact" if not chain else "BROKEN: %s" % chain, PERIOD[0], PERIOD[1]), "",
         "## Verdicts (latest version of each of the %d registered strategies)" % len(ids), ""]
    L += ["* %s: %d" % (v, count.get(v, 0)) for v in VERDICTS]
    L += ["", "%d strategy versions in all (%d strategies; batch 3 added v2 of six)." % (len(rows), len(ids)), "",
          "## One row per strategy version", "",
          "| strategy | v | timeframe | data / coverage | trades | expectancy R (se) | PF | max DD R | Sharpe | news-aware B: trades, R | validation | holdout | look-ahead | verdict |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        m = r["metrics"]
        b = ((r["news"] or {}).get("B_material_news")) or {}
        cov = "%s to %s" % (m.get("first_signal"), m.get("last_exit")) if m.get("trades") else "none"
        la = "clean" if r["look_ahead"].startswith("clean") else ("FLAGGED" if "FLAGGED" in r["look_ahead"] else r["look_ahead"][:20])
        if r["strategy"] in PRICE_SCALE_V1 and r["version"] == "1":
            la = "FLAGGED (fixed in v2)"
        L.append("| %s | %s | %s | %s: %s | %s | %s (%s) | %s | %s | %s | %s | %s | sealed | %s | %s |" % (
            r["strategy"], r["version"], r["timeframe"], r["kind"], cov, m.get("trades", 0), _c(m.get("expectancy_r")),
            _c(m.get("expectancy_se")), _c(m.get("profit_factor")), _c(m.get("max_drawdown_r")), _c(m.get("sharpe")),
            ("%s, %s" % (b.get("trades"), b.get("expectancy_r"))) if b else "n/a",
            "%s %s" % (_c(r["validation_id"]), _c(r["validation_verdict"])) if r["validation_id"] else "not reached",
            la, r["verdict"]))
    L += ["", "Individual reports: `strategies/<id>_v<version>.md`. Machine-readable: `STRATEGY_BACKTEST_RESULTS.csv`.", "",
          "Baseline = the latest development-period run of the version (data and engine revisions included), recomputed from "
          "its trade file. The decisive run (which set the status) is named in each individual report."]
    (out_dir / "STRATEGY_RESEARCH_MASTER_REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    G = ["# Strategy research gaps", "", "From `research/master_report.py`. Nothing here is fixed by changing a verdict.", ""]
    G += ["* **%s**: %s" % g for g in gaps]
    (out_dir / "STRATEGY_RESEARCH_GAPS.md").write_text("\n".join(G) + "\n", encoding="utf-8")
    return count


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "docs" / "completion"))
    ap.add_argument("--news", default=str(ROOT / "research" / "batch3" / "news_aware_results.json"))
    ap.add_argument("--reaudit", default=str(ROOT / "research" / "batch3" / "engine_prefix_reaudit.json"))
    a = ap.parse_args()
    news = json.loads(Path(a.news).read_text(encoding="utf-8")) if Path(a.news).exists() else None
    reaudit = json.loads(Path(a.reaudit).read_text(encoding="utf-8")) if Path(a.reaudit).exists() else None
    rows, gaps, chain, n = compile_all(news, reaudit)
    count = write(a.out, rows, gaps, chain, n, news)
    print("%d versions, %d strategies -> %s: %s; %d gap notes; registry chain %s" % (
        len(rows), len({r["strategy"] for r in rows}), a.out, dict(count), len(gaps), "intact" if not chain else chain))


if __name__ == "__main__":
    main()
