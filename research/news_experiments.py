"""Controlled news-aware experiments on the development period (research batch 3).

    python research/news_experiments.py [--archive ../news_history/gdelt_gkg1] [--out research/batch3]

For every cash-equity strategy (per-stock and cross-sectional), the SAME rules, data, costs, slippage, sizing and
liquidity policy are run several times; only the news filter differs:

  A  baseline: no news filter
  B  news-aware: an entry is refused when the stock had material news (earnings, deals, legal / regulatory,
     management) that was AVAILABLE before the entry and dated within the 3 calendar days before the signal
  C  ablations: B with one news group at a time (earnings, deals, legal_regulatory, management,
     market_commentary, other)

No look-ahead: GDELT publishes day D's file on D+1 (US morning), so a record dated D is used only from D+2
(history_gdelt.available_on). A signal at the close of S enters at the open of S+1, so it may use records dated S-1 and
earlier: the filter window is [S-3, S-1].

A per-stock strategy's refused signal simply does not trade (the stock stays free for its next signal). A
cross-sectional strategy's refused stock leaves the candidate pool BEFORE selection, so the next-ranked stock takes
its place.

Index futures and options strategies are not run: the archive has company news and no reliable market-wide
(RBI / SEBI) events, so there is nothing for them to filter on. Intraday strategies have no development data.

Nothing here is a protocol stage: no status moves and the registry is not written. The holdout is not read.
"""

import argparse
import datetime as _dt
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research"))

from india_quant.news import history_gdelt as G  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from india_quant.strategy import registry  # noqa: E402
import master_report as M  # noqa: E402

MATERIAL = ("earnings", "deals", "legal_regulatory", "management")
GROUPS = MATERIAL + ("market_commentary", "other")
WINDOW_DAYS = 3


def load_index(archive):
    """{symbol: {day: set(groups)}} from every finished day of every part. -> (index, coverage)."""
    idx = defaultdict(lambda: defaultdict(set))
    cov = {}
    for part in sorted(Path(archive).glob("part_*")):
        man_p = part / "manifest.json"
        if not man_p.exists():
            continue
        man = json.loads(man_p.read_text(encoding="utf-8"))
        for day, v in man["days"].items():
            cov[day] = v["state"]
            if v["state"] != "ok":
                continue
            p = part / "days" / ("%s.jsonl" % day)
            d = _dt.date.fromisoformat(day)
            for line in p.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                for s in r["symbols"]:
                    idx[s][d].update(r["groups"])
    return idx, cov


class NewsFilter:
    """Wraps a strategy (after runner.Gated) and refuses entries on news available before the entry."""

    def __init__(self, inner, idx, groups, sym_of_bars):
        self.inner, self.idx, self.groups, self.sym_of = inner, idx, set(groups), sym_of_bars
        self.refused = []

    def blocked(self, sym, signal_day):
        days = self.idx.get(sym)
        if not days:
            return False
        for k in range(1, WINDOW_DAYS + 1):
            d = signal_day - _dt.timedelta(days=k)
            if G.available_on(d) <= signal_day + _dt.timedelta(days=1) and days.get(d, set()) & self.groups:
                return True
        return False

    @property
    def definition(self):
        return self.inner.definition

    def prepare(self, bars, ctx):
        return self.inner.prepare(bars, ctx)

    def signal_at(self, i, bars, f, ctx):
        sig = self.inner.signal_at(i, bars, f, ctx)
        if sig is not None:
            sym = self.sym_of.get(id(bars))
            if sym and self.blocked(sym, bars[i]["d"]):
                self.refused.append((sym, bars[i]["d"]))
                return None
        return sig

    def exit_plan(self, i, bars, f, ctx):
        return self.inner.exit_plan(i, bars, f, ctx)

    def rebalance_dates(self, calendar):
        return self.inner.rebalance_dates(calendar)

    def select(self, d, snapshot, ctx):
        keep = {}
        for s, v in snapshot.items():
            if self.blocked(s, d):
                self.refused.append((s, d))
            else:
                keep[s] = v
        return self.inner.select(d, keep, ctx)


def _plain(trades):
    """Engine trades -> the trade-file shape master_report.metrics reads (ISO dates)."""
    out = []
    for t in trades:
        t = dict(t)
        for k in ("signal_date", "entry_date", "exit_date"):
            if hasattr(t.get(k), "isoformat"):
                t[k] = t[k].isoformat()
        out.append(t)
    return out


def run_variant(strategy, ds, protocol, idx, groups):
    if groups is None:
        return _plain(R.run(strategy, ds, protocol)), 0
    sym_of = {id(bl): s for s, bl in ds.bars.items()}
    wrapped = NewsFilter(strategy, idx, groups, sym_of)
    return _plain(R.run(wrapped, ds, protocol)), len(wrapped.refused)


def strategies():
    out = []
    for key in registry.keys():
        cls = registry.REGISTRY[key]
        d = cls.DEFINITION
        if d.kind not in ("per_stock", "cross_sectional"):
            continue
        sid, v = key.split("@")
        if sid in ("breakout_20d", "bull_flag", "reclaim_ma20", "oversold", "oversold_bounce") and v == "1":
            continue                     # v1 reads an adjusted price (look-ahead); the corrected v2 is used
        if sid.startswith("syn_"):
            continue
        out.append(key)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", default=str(ROOT.parent / "news_history" / "gdelt_gkg1"))
    ap.add_argument("--out", default=str(ROOT / "research" / "batch3"))
    ap.add_argument("--only")
    a = ap.parse_args()
    idx, cov = load_index(a.archive)
    lo, hi = _dt.date(2020, 7, 1), _dt.date(2025, 10, 31)
    need = [lo - _dt.timedelta(days=WINDOW_DAYS) + _dt.timedelta(days=k) for k in range((hi - lo).days + WINDOW_DAYS + 1)]
    missing = [d.isoformat() for d in need if cov.get(d.isoformat()) != "ok"]
    protocol, psha = R.load_protocol()
    regime = M.nifty_regime()
    out = {"archive": a.archive, "archive_days_ok": sum(1 for v in cov.values() if v == "ok"),
           "archive_days_missing_in_period": missing, "window_days": WINDOW_DAYS,
           "availability_lag_days": G.AVAILABLE_LAG_DAYS, "protocol_sha256": psha, "strategies": {}}
    ds = None
    keys = [k for k in strategies() if not a.only or k.split("@")[0] in a.only.split(",")]
    if not keys:
        ap.error("no matching strategies")
    variants = [("A_baseline", None), ("B_material_news", MATERIAL)] + [("C_" + g, (g,)) for g in GROUPS]
    for key in keys:
        sid, v = key.split("@")
        s = registry.get(sid, v)
        if ds is None:
            ds = R.dataset(s.definition.kind, str(ROOT.parent / "qdata"), protocol, "development")
            out["data"] = ds.manifest
        row = {}
        for name, groups in variants:
            trades, refused = run_variant(s, ds, protocol, idx, groups)
            m = M.metrics(trades, regime)
            m.pop("by_instrument_class", None)
            body = json.dumps(sorted((t["symbol"], str(t["signal_date"]), t["r_net"]) for t in trades)).encode()
            m.update(refused_signals=refused, trades_sha256=hashlib.sha256(body).hexdigest(),
                     tail_5pct_r=_tail(trades), costs_r=round(sum(t["r"] - t["r_net"] for t in trades), 2))
            row[name] = m
            print("%s %s: trades %s, expectancy %s, refused %d" % (key, name, m.get("trades"), m.get("expectancy_r"),
                                                                   refused), flush=True)
        out["strategies"][key] = row
    directory = Path(a.out)
    directory.mkdir(parents=True, exist_ok=True)
    suffix = "_only_" + hashlib.sha256(",".join(keys).encode()).hexdigest()[:12] if a.only else ""
    destination = directory / ("news_aware_results" + suffix + ".json")
    temporary = destination.with_suffix(".tmp")
    temporary.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    temporary.replace(destination)
    return 0


def _tail(trades, pct=5):
    rn = sorted(t["r_net"] for t in trades)
    if not rn:
        return None
    k = max(1, len(rn) * pct // 100)
    return round(sum(rn[:k]) / k, 4)


if __name__ == "__main__":
    sys.exit(main())
