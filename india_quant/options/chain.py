"""Index option chains from NSE's F&O bhavcopies.

    extract(root)        validated fo days -> processed/optidx.parquet
    Chain(rows)          look-ups by symbol, date, expiry, strike and type

The extract keeps NIFTY and BANKNIFTY options within 45 days of expiry and within 20 % of that
day's near-month future. Untraded rows are kept: they show what was listed.

Forward: NSE's underlying column is empty before UDiFF (2024-07-05), so the forward comes from
put-call parity at the day's closes: F = K + C - P at the strike where both traded and |C - P| is
smallest. Same-day closes only, so a signal at the close can use it.

Re-dated expiries: NSE moves the expiry of live contracts (see futures/series.py). An expiry that
disappears before its date, when a new one within 6 days appears the same session, is the same
contract; Chain.resolve follows it. Weekly and monthly contracts are told apart by the calendar:
the monthly is the last listed expiry of its month.
"""

import calendar
import datetime as _dt
from collections import namedtuple
from pathlib import Path

from ..futures.series import weekdays_after

SYMBOLS = ("NIFTY", "BANKNIFTY")
COLUMNS = ["date", "symbol", "expiry", "strike", "option_type", "open", "high", "low", "close", "settle", "contracts",
           "oi", "lot"]
MAX_DAYS = 45
MAX_MONEYNESS = 0.20
REDATE_DAYS = 6

Quote = namedtuple("Quote", "open high low close settle contracts lot")


class ChainError(RuntimeError):
    pass


def extract(root, symbols=SYMBOLS, log=print):
    """-> rows written. Needs processed/futidx.parquet for each day's near-month future."""
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    root = Path(root)
    fut = pq.read_table(root / "processed" / "futidx.parquet",
                        columns=["date", "symbol", "expiry", "close", "contracts", "open"]).to_pylist()
    near = {}
    for r in fut:
        if (r["contracts"] or 0) > 0 and (r["open"] or 0) > 0 and r["expiry"] >= r["date"]:
            k = (r["date"], r["symbol"])
            if k not in near or r["expiry"] < near[k][0]:
                near[k] = (r["expiry"], r["close"])
    files = sorted((root / "validated" / "fo").glob("*.parquet"))
    parts = []
    for p in files:
        d = _dt.date.fromisoformat(p.stem)
        t = pq.read_table(p, columns=COLUMNS + ["instrument", "valid"])
        t = t.filter(pc.and_(pc.equal(t["instrument"], "OPTIDX"), t["valid"]))
        keep = []
        for s in symbols:
            n = near.get((d, s))
            if not n:
                continue
            x = t.filter(pc.equal(t["symbol"], s))
            x = x.filter(pc.less_equal(x["expiry"], d + _dt.timedelta(days=MAX_DAYS)))
            x = x.filter(pc.and_(pc.greater_equal(x["strike"], n[1] * (1 - MAX_MONEYNESS)),
                                 pc.less_equal(x["strike"], n[1] * (1 + MAX_MONEYNESS))))
            keep.append(x.select(COLUMNS))
        if keep:
            parts.append(pa.concat_tables(keep))
    t = pa.concat_tables(parts)
    out = root / "processed" / "optidx.parquet"
    meta = {"source": "validated/fo OPTIDX, within %d days and %.0f %% of the near future" %
                      (MAX_DAYS, MAX_MONEYNESS * 100),
            "built_at": _dt.datetime.now(_dt.timezone.utc).isoformat()}
    from ..data.atomic import publish_parquet
    publish_parquet(t.replace_schema_metadata(meta), out)
    log("optidx: %d rows from %d days" % (t.num_rows, len(files)))
    return t.num_rows


class Chain:
    def __init__(self, rows):
        """rows = dicts with COLUMNS."""
        self.q = {}
        for r in rows:
            day = self.q.setdefault(r["symbol"], {}).setdefault(r["date"], {})
            day[(r["expiry"], r["strike"], r["option_type"])] = Quote(
                r["open"] or 0.0, r["high"] or 0.0, r["low"] or 0.0, r["close"] or 0.0, r["settle"] or 0.0,
                r["contracts"] or 0, r.get("lot"))
        self.listed = {s: {d: {k[0] for k in day} for d, day in days.items()} for s, days in self.q.items()}
        self.moves = {s: self._find_moves(s) for s in self.q}

    def _find_moves(self, s):
        """{old expiry: (date of the change, new expiry)} for contracts NSE re-dated."""
        out, days = {}, sorted(self.listed[s])
        for a, b in zip(days, days[1:]):
            gone = {e for e in self.listed[s][a] - self.listed[s][b] if e >= b}
            new = self.listed[s][b] - self.listed[s][a]
            for e in sorted(gone):
                near = sorted((abs((n - e).days), n) for n in new if abs((n - e).days) <= REDATE_DAYS)
                if near:
                    out[e] = (b, near[0][1])
                    new = new - {near[0][1]}
        return out

    def resolve(self, s, expiry, d):
        """The expiry a contract carries on date d, following NSE's re-dating up to d only."""
        m = self.moves.get(s, {})
        seen = 0
        while expiry in m and m[expiry][0] <= d and seen < 5:
            expiry, seen = m[expiry][1], seen + 1
        return expiry

    def quote(self, s, d, expiry, strike, kind):
        day = self.q.get(s, {}).get(d)
        return day.get((self.resolve(s, expiry, d), strike, kind)) if day else None

    def expiries(self, s, d):
        return sorted(e for e in self.listed.get(s, {}).get(d, ()) if e >= d)

    def monthlies(self, s, d):
        """The last listed expiry of each calendar month, as listed on d, if it lies in the month's last 9
        days: while a month's later weeklies are not listed yet, an early weekly is not its monthly."""
        out = {}
        for e in self.expiries(s, d):
            out[(e.year, e.month)] = e
        return sorted(e for e in out.values()
                      if e.day >= calendar.monthrange(e.year, e.month)[1] - 8)

    def strikes(self, s, d, expiry, kind, min_contracts=1):
        day = self.q.get(s, {}).get(d, {})
        return sorted(k[1] for k, q in day.items() if k[0] == expiry and k[2] == kind and q.contracts >= min_contracts
                      and q.close > 0)

    def forward(self, s, d, expiry):
        """Put-call parity at the day's closes; None when no strike traded on both sides."""
        day = self.q.get(s, {}).get(d, {})
        best = None
        for k in self.strikes(s, d, expiry, "CE"):
            p = day.get((expiry, k, "PE"))
            if p is None or p.contracts < 1 or p.close <= 0:
                continue
            c = day[(expiry, k, "CE")]
            gap = abs(c.close - p.close)
            if best is None or gap < best[0]:
                best = (gap, k + c.close - p.close)
        return best[1] if best else None

    def straddle(self, s, d, expiry, min_contracts=1):
        """(ATM strike, call + put close, forward) at the listed strike nearest the forward, or None."""
        f = self.forward(s, d, expiry)
        if f is None:
            return None
        both = set(self.strikes(s, d, expiry, "CE", min_contracts)) & set(self.strikes(s, d, expiry, "PE", min_contracts))
        if not both:
            return None
        k = min(both, key=lambda x: (abs(x - f), x))
        day = self.q[s][d]
        return k, day[(expiry, k, "CE")].close + day[(expiry, k, "PE")].close, f

    def pick(self, s, d, expiry, kind, target, min_contracts=1):
        """The strike nearest `target` with at least min_contracts traded on d, or None."""
        ks = self.strikes(s, d, expiry, kind, min_contracts)
        return min(ks, key=lambda x: (abs(x - target), x)) if ks else None


def load(root, first=None, last=None):
    """A Chain from processed/optidx.parquet, rows dated first..last only (the holdout cut)."""
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    path = Path(root) / "processed" / "optidx.parquet"
    if not path.exists():
        raise ChainError("no %s: run python -m india_quant.options extract --root %s" % (path, root))
    t = pq.read_table(path, columns=COLUMNS)
    if first:
        t = t.filter(pc.greater_equal(t["date"], first))
    if last:
        t = t.filter(pc.less_equal(t["date"], last))
    return Chain(t.to_pylist())

