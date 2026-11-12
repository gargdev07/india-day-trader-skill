"""The columnar cash processing and the incremental caches give exactly what one row-by-row pass over every validated
file gives. REFERENCE below is that row-by-row pass (the implementation the columnar one replaced), run on synthetic
validated files that exercise every branch: renamed symbols, a stock moving EQ -> BE -> EQ, duplicate rows, a confirmed
split, an unconfirmed jump, an ISIN change, null volumes and invalid rows."""

import datetime as _dt
import json
import os
import shutil
import tempfile
import time
import unittest
from pathlib import Path

D = _dt.date

REFERENCE = r'''
def process_cash(root, series=("EQ",), log=print, store=None, fetcher=None):
    """Valid EQ rows -> split/bonus-adjusted series, corporate actions and the cash instrument master.
    Candidates come from NSE's prices and ISINs; with a fetcher they are confirmed against Yahoo's split
    events, and only confirmed ones are adjusted. Without one, nothing is adjusted and every candidate
    is reported as unconfirmed."""
    pa, pq = _pa()
    by_sym, master, any_series = {}, {}, {}
    changes = symbol_changes(store) if store is not None else {}
    renamed = set()
    for p in _validated(root, "cm"):
        t = pq.read_table(p, columns=["date", "symbol", "series", "isin", "open", "high", "low", "close",
                                      "prev_close", "volume", "valid"]).to_pylist()
        for r in t:
            r["symbol_as_traded"] = r["symbol"]
            if changes:
                cur = current_symbol(r["symbol"], r["date"], changes)
                if cur != r["symbol"]:
                    renamed.add((r["symbol"], cur))
                    r["symbol"] = cur
            m = master.setdefault((r["symbol"], r["series"]), {"symbol": r["symbol"], "series": r["series"],
                                                               "isins": set(), "first": r["date"], "last": r["date"],
                                                               "days": 0})
            m["isins"].add(r["isin"] or "")
            m["first"], m["last"] = min(m["first"], r["date"]), max(m["last"], r["date"])
            m["days"] += 1
            if r["valid"]:
                if r["series"] in series:
                    by_sym.setdefault(r["symbol"], []).append(r)
                # a stock can leave EQ for BE/BZ and come back: follow its close in whatever series it
                # traded, or the move between series looks like a corporate action
                day = any_series.setdefault(r["symbol"], {})
                if r["date"] not in day or r["series"] in series:
                    day[r["date"]] = (r["close"], r["isin"])
    for rows in by_sym.values():
        rows.sort(key=lambda r: r["date"])
    cands = quality.split_candidates(
        {s: [(d, c, i) for d, (c, i) in sorted(days.items())] for s, days in any_series.items() if s in by_sym})
    confirmed_by = {}
    if fetcher is not None and store is not None and cands:
        dates = [r["date"] for rows in by_sym.values() for r in rows]
        lo, hi = min(dates), max(dates)
        index = yahoo.stored_index(store)
        need = {}
        for c in cands:                      # a match may sit one day after the candidate
            need[c["symbol"]] = max(need.get(c["symbol"], lo), min(c["date"] + _dt.timedelta(days=1), hi))
        for sym in sorted(need):
            confirmed_by[sym] = yahoo.splits(store, fetcher, sym, lo, hi, need_through=need[sym], index=index)
    events, unconfirmed = quality.confirm(cands, confirmed_by)
    ev_by = {}
    for e in events:
        ev_by.setdefault(e["symbol"], []).append(e)
    adj = []
    suspect = {(u["symbol"], u["date"]) for u in unconfirmed}
    for s, rows in by_sym.items():
        f = quality.adjustment_factors([(r["date"],) for r in rows], ev_by.get(s, []))
        for r in rows:
            k = f[r["date"]]
            adj.append({"date": r["date"], "symbol": s, "symbol_as_traded": r["symbol_as_traded"],
                        "open": r["open"] * k, "high": r["high"] * k,
                        "low": r["low"] * k, "close": r["close"] * k, "close_raw": r["close"],
                        "volume": int(round((r["volume"] or 0) / k)) if k else r["volume"], "adj_factor": k,
                        "suspect_jump": (s, r["date"]) in suspect})   # unconfirmed split/bonus: exclude trades over it
    out = Path(root) / "processed"
    out.mkdir(parents=True, exist_ok=True)
    meta = {"process": PROCESS_VERSION, "parser": nse.PARSER_VERSION,
            "built_at": _dt.datetime.now(_dt.timezone.utc).isoformat(), "series": ",".join(series)}
    _write(pa, pq, out / "cash_eq_adjusted.parquet", adj, meta)
    _write(pa, pq, out / "corporate_actions.parquet", events, meta)
    _write(pa, pq, out / "split_candidates_unconfirmed.parquet", unconfirmed, meta)
    _write(pa, pq, out / "instruments_cash.parquet",
           [dict(m, isins="|".join(sorted(i for i in m["isins"] if i))) for m in master.values()], meta)
    return {"symbols": len(by_sym), "rows": len(adj), "split_candidates": len(cands),
            "splits_confirmed": sum(1 for e in events if e["kind"] == "split_bonus"),
            "isin_follow_ons": sum(1 for e in events if e["kind"] == "isin_change_after_event"),
            "isin_changes_no_price_effect": sum(1 for e in events if e["kind"] == "isin_change_no_price_effect"),
            "candidates_unconfirmed": len(unconfirmed),
            "renamed_symbols_stitched": len(renamed),
            "isin_change_unconfirmed": sum(1 for c in unconfirmed if c["isin_changed"]),
            "instruments": len(master)}
'''


def _have_pyarrow():
    try:
        import pyarrow  # noqa: F401
        return True
    except ImportError:
        return False


def _reference():
    from india_quant.data import pipeline as P
    ns = dict(vars(P))
    exec(REFERENCE, ns)
    return ns["process_cash"]


class _Yahoo:
    """Answers split requests from a fixed table; counts calls."""

    def __init__(self, splits):
        self.splits, self.calls = splits, []

    def get(self, url):
        self.calls.append(url)
        sym = url.split("/chart/")[1].split(".NS")[0]
        ev = {str(i): {"date": int(_dt.datetime.combine(d, _dt.time(9), _dt.timezone(_dt.timedelta(hours=5, minutes=30))).timestamp()),
                       "numerator": num, "denominator": den} for i, (d, num, den) in enumerate(self.splits.get(sym, []))}
        return 200, json.dumps({"chart": {"result": [{"meta": {"symbol": sym + ".NS"}, "timestamp": [1, 2, 3],
                                                       "events": {"splits": ev}}], "error": None}}).encode()


def _row(d, sym, series, close, isin="INE1", volume=1000, valid=True, opn=None):
    o = close if opn is None else opn
    return {"date": d, "symbol": sym, "series": series, "isin": isin, "open": o, "high": max(o, close) * 1.01,
            "low": min(o, close) * 0.99, "close": close, "last": close, "prev_close": close, "volume": volume,
            "turnover": 1.0, "trades": 1, "flags": "", "valid": valid}


def _days(n, start=D(2025, 1, 1)):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += _dt.timedelta(days=1)
    return out


def _synthetic():
    """{date: [rows]} over 14 sessions."""
    days = _days(14)
    by = {d: [] for d in days}
    for i, d in enumerate(days):
        by[d].append(_row(d, "AAA", "EQ", 100 + i))                                  # plain
        # SPLITCO: 2:1 split on day 7 with a new ISIN, confirmed by Yahoo
        by[d].append(_row(d, "SPLITCO", "EQ", (200 + i) if i < 7 else (100 + i), "INE2" if i < 7 else "INE2X"))
        # JUMPY: an unexplained fall on day 9 (unconfirmed, suspect)
        by[d].append(_row(d, "JUMPY", "EQ", 300 if i < 9 else 150, volume=None if i == 3 else 500))
        # MOVER: EQ, then BE on days 4-6 (exit series), back to EQ; also an invalid row
        by[d].append(_row(d, "MOVER", "BE" if 4 <= i <= 6 else "EQ", 50 + 0.5 * i))
        if i == 5:
            by[d].append(_row(d, "MOVER", "BZ", 49.0))
        if i == 8:
            by[d].append(_row(d, "MOVER", "EQ", 999.0, valid=False))
        # OLDNAME renamed to NEWNAME from day 6 (NSE's symbol-change list); prices continuous
        by[d].append(_row(d, "OLDNAME" if i < 6 else "NEWNAME", "EQ", 80 + i))
        # DUP: two EQ rows on day 2 (the later one counts for the any-series close), and a SM-series row
        by[d].append(_row(d, "DUP", "EQ", 10 + i, isin=None if i == 1 else "INE9"))
        if i == 2:
            by[d].append(_row(d, "DUP", "EQ", 30.0))
        by[d].append(_row(d, "SMEONLY", "SM", 5 + i))
        if i >= 10:                                                                   # a late listing
            by[d].insert(0, _row(d, "LATE", "EQ", 400 - i))
    return days, by


def _write_validated(root, d, rows, segment="cm"):
    import pyarrow as pa
    from india_quant.data import pipeline as P
    from india_quant.data.atomic import publish_parquet
    schema = P._schema(pa, segment)
    out = Path(root) / "validated" / segment / ("%s.parquet" % d.isoformat())
    out.parent.mkdir(parents=True, exist_ok=True)
    publish_parquet(pa.Table.from_pylist([{k: r.get(k) for k in schema.names} for r in rows], schema=schema), out)


def _outputs(root):
    import pyarrow.parquet as pq
    return {f: pq.read_table(Path(root) / "processed" / ("%s.parquet" % f)).replace_schema_metadata(None)
            for f in ("cash_eq_adjusted", "corporate_actions", "split_candidates_unconfirmed", "instruments_cash")}


@unittest.skipUnless(_have_pyarrow(), "pyarrow not installed")
class ColumnarCash(unittest.TestCase):
    def setUp(self):
        from india_quant.data.store import RawStore
        self.tmp = tempfile.mkdtemp()
        self.days, self.by = _synthetic()
        for d, rows in self.by.items():
            _write_validated(self.tmp, d, rows)
        self.store = RawStore(self.tmp)
        eff = self.days[6].strftime("%d-%b-%Y").upper()
        self.store.put("nse", "reference", "symbolchange_2025-02-01.csv",
                       ("SR,OLD SYMBOL,NEW SYMBOL,DATE\n1,OLDNAME,NEWNAME,%s\n" % eff).encode(), "fixture")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _both(self, **kw):
        from india_quant.data import pipeline as P
        ref = _reference()
        a = ref(self.tmp, store=self.store, **kw)
        ra = _outputs(self.tmp)
        b = P.process_cash(self.tmp, store=self.store, **kw)
        rb = _outputs(self.tmp)
        return a, ra, b, rb

    def assertSame(self, ra, rb):
        for f in ra:
            self.assertEqual(ra[f].schema, rb[f].schema, f)
            self.assertTrue(ra[f].equals(rb[f]), "%s differs:\n%s\n%s" % (f, ra[f].to_pylist()[:5], rb[f].to_pylist()[:5]))

    def test_identical_to_the_row_by_row_pass_with_a_second_source(self):
        a, ra, b, rb = self._both(fetcher=_Yahoo({"SPLITCO": [(self.days[7], 2, 1)]}))
        self.assertEqual(a, b)
        self.assertSame(ra, rb)
        self.assertEqual(b["splits_confirmed"], 1)
        self.assertEqual(b["renamed_symbols_stitched"], 1)
        rows = rb["cash_eq_adjusted"].to_pylist()
        self.assertEqual({r["symbol"] for r in rows}, {"AAA", "SPLITCO", "JUMPY", "MOVER", "NEWNAME", "DUP", "LATE"})
        self.assertTrue(any(r["suspect_jump"] for r in rows if r["symbol"] == "JUMPY"))
        self.assertEqual([r["adj_factor"] for r in rows if r["symbol"] == "SPLITCO"][:2], [0.5, 0.5])

    def test_identical_without_a_second_source(self):
        a, ra, b, rb = self._both()
        self.assertEqual(a, b)
        self.assertSame(ra, rb)
        self.assertEqual(b["splits_confirmed"], 0)

    def test_stored_split_answers_are_reused_when_they_cover_the_candidates(self):
        from india_quant.data import pipeline as P
        y = _Yahoo({"SPLITCO": [(self.days[7], 2, 1)]})
        P.process_cash(self.tmp, store=self.store, fetcher=y)
        first = len(y.calls)
        self.assertGreater(first, 0)
        nd = self.days[-1] + _dt.timedelta(days=1)                # one more session, no new candidate
        _write_validated(self.tmp, nd, [_row(nd, "AAA", "EQ", 120), _row(nd, "SPLITCO", "EQ", 115, "INE2X"),
                                         _row(nd, "JUMPY", "EQ", 151), _row(nd, "MOVER", "EQ", 58),
                                         _row(nd, "NEWNAME", "EQ", 95), _row(nd, "DUP", "EQ", 25, "INE9")])
        out = P.process_cash(self.tmp, store=self.store, fetcher=y)
        self.assertEqual(len(y.calls), first)                    # nothing downloaded again
        self.assertEqual(out["splits_confirmed"], 1)
        nd2 = nd + _dt.timedelta(days=1)                          # a new candidate after the stored answers: asked again
        _write_validated(self.tmp, nd2, [_row(nd2, "AAA", "EQ", 40)])
        P.process_cash(self.tmp, store=self.store, fetcher=y)
        self.assertEqual(len(y.calls), first + 1)

    def test_empty(self):
        from india_quant.data import pipeline as P
        with tempfile.TemporaryDirectory() as tmp:
            out = P.process_cash(tmp)
            self.assertEqual((out["rows"], out["symbols"], out["instruments"]), (0, 0, 0))


@unittest.skipUnless(_have_pyarrow(), "pyarrow not installed")
class IncrementalCaches(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.days, self.by = _synthetic()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _full(self, segment, columns):
        import pyarrow as pa
        import pyarrow.parquet as pq
        files = sorted((Path(self.tmp) / "validated" / segment).glob("*.parquet"))
        return pa.concat_tables([pq.read_table(p, columns=columns) for p in files])

    def test_column_cache_equals_a_full_read_through_adds_changes_and_removals(self):
        from india_quant.data import colcache
        cols = ["date", "symbol", "series", "close", "valid"]
        for d in self.days[:8]:
            _write_validated(self.tmp, d, self.by[d])
        t, n = colcache.table(self.tmp, "cm", cols, "t")
        self.assertEqual(n, 8)
        self.assertTrue(t.equals(self._full("cm", cols)))
        for d in self.days[8:]:
            _write_validated(self.tmp, d, self.by[d])
        t, n = colcache.table(self.tmp, "cm", cols, "t")
        self.assertEqual(n, 6)                                    # only the new days are read
        self.assertTrue(t.equals(self._full("cm", cols)))
        t, n = colcache.table(self.tmp, "cm", cols, "t")
        self.assertEqual(n, 0)
        self.assertTrue(t.equals(self._full("cm", cols)))
        time.sleep(0.02)
        _write_validated(self.tmp, self.days[3], self.by[self.days[3]][:2])      # a rebuilt day
        os.remove(Path(self.tmp) / "validated" / "cm" / ("%s.parquet" % self.days[5].isoformat()))
        t, n = colcache.table(self.tmp, "cm", cols, "t")
        self.assertEqual(n, 1)
        self.assertTrue(t.equals(self._full("cm", cols)))
        early = self.days[0] - _dt.timedelta(days=3)                              # a day older than every cached one
        _write_validated(self.tmp, early, [_row(early, "AAA", "EQ", 1.0)])
        t, n = colcache.table(self.tmp, "cm", cols, "t")
        self.assertEqual(n, 1)
        self.assertTrue(t.equals(self._full("cm", cols)))

    def test_a_different_filter_or_column_list_never_reuses_the_cache(self):
        import pyarrow.compute as pc
        from india_quant.data import colcache
        for d in self.days:
            _write_validated(self.tmp, d, self.by[d])
        colcache.table(self.tmp, "cm", ["date", "symbol"], "t")
        _, n = colcache.table(self.tmp, "cm", ["date", "symbol", "close"], "t")
        self.assertEqual(n, len(self.days))
        t, n = colcache.table(self.tmp, "cm", ["date", "symbol", "close"], "t",
                              lambda x: x.filter(pc.equal(x["symbol"], "AAA")), "AAA only")
        self.assertEqual(n, len(self.days))
        self.assertEqual(set(t["symbol"].to_pylist()), {"AAA"})

    def _fo_rows(self, d, i):
        base = {"date": d, "flags": "", "valid": True, "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "settle": 1.0,
                "value": 1.0, "oi": 10, "oi_change": 0, "underlying": 1.0}
        exp = D(2025, 1, 30) if i < 10 else D(2025, 2, 27)
        rows = [dict(base, symbol="NIFTY", instrument="FUTIDX", expiry=exp, contracts=5 + i, lot=75 if i < 6 else 50,
                     lot_source="udiff"),
                dict(base, symbol="BANKNIFTY", instrument="FUTIDX", expiry=exp, contracts=0, lot=None, lot_source=None),
                dict(base, symbol="NIFTY", instrument="OPTIDX", expiry=exp, strike=20000.0 + 100 * (i % 3), option_type="CE",
                     contracts=i % 2, lot=75, lot_source="udiff" if i % 2 else "legacy"),
                dict(base, symbol="RELIANCE", instrument="OPTSTK", expiry=exp, strike=3000.0, option_type="PE", contracts=1, lot=500,
                     lot_source="udiff"),
                dict(base, symbol="NIFTY", instrument="FUTIDX", expiry=exp, contracts=3, lot=75, lot_source="udiff", valid=False)]
        return rows

    def test_fo_master_and_futures_incremental_equal_a_full_pass(self):
        import pyarrow.parquet as pq
        from india_quant.data import pipeline as P
        from india_quant.futures import series as FS

        def snap():
            return (pq.read_table(Path(self.tmp) / "processed" / "fo_contracts.parquet").replace_schema_metadata(None),
                    pq.read_table(Path(self.tmp) / "processed" / "futidx.parquet").replace_schema_metadata(None))

        def fresh():
            shutil.rmtree(Path(self.tmp) / "processed" / "cache", ignore_errors=True)
            P.process_fo_master(self.tmp, log=lambda *a: None)
            FS.extract(self.tmp, log=lambda *a: None)
            return snap()

        for i, d in enumerate(self.days[:7]):
            _write_validated(self.tmp, d, self._fo_rows(d, i), "fo")
        P.process_fo_master(self.tmp)
        FS.extract(self.tmp, log=lambda *a: None)
        for i, d in enumerate(self.days[7:], 7):
            _write_validated(self.tmp, d, self._fo_rows(d, i), "fo")
        P.process_fo_master(self.tmp)
        FS.extract(self.tmp, log=lambda *a: None)
        inc = snap()
        full = fresh()
        for a, b in zip(inc, full):
            self.assertEqual(a.schema, b.schema)
            self.assertTrue(a.equals(b))
        self.assertNotIn("OPTSTK", inc[0]["instrument"].to_pylist())
        time.sleep(0.02)
        _write_validated(self.tmp, self.days[2], self._fo_rows(self.days[2], 2)[:1], "fo")   # a rebuilt day: full pass
        P.process_fo_master(self.tmp)
        FS.extract(self.tmp, log=lambda *a: None)
        inc = snap()
        for a, b in zip(inc, fresh()):
            self.assertTrue(a.equals(b))


@unittest.skipUnless(_have_pyarrow(), "pyarrow not installed")
class ColumnarCandidates(unittest.TestCase):
    def test_same_candidates_as_the_row_by_row_rule_on_random_series(self):
        import random
        import numpy as np
        import pyarrow as pa
        from india_quant.data import pipeline as P, quality
        rnd = random.Random(7)
        for trial in range(30):
            series, flat = {}, []
            for s in range(rnd.randint(1, 6)):
                sym, px, isin, rows = "S%d" % s, 100.0, "I%d" % s, []
                for i, d in enumerate(_days(rnd.randint(1, 25))):
                    r = rnd.random()
                    if r < 0.08:
                        close = None
                    elif r < 0.14:
                        close = 0.0
                    else:
                        px *= rnd.choice([1.0, 1.01, 0.99, 0.5, 2.0, 0.8, 0.77, 1.7, 1.6])
                        close = px
                    if rnd.random() < 0.1:
                        isin = rnd.choice([None, "", "I%dX%d" % (s, i), isin])
                    rows.append((d, close, isin))
                series[sym] = rows
                flat += [(sym,) + r for r in rows]
            ref = quality.split_candidates(series)
            names = sorted(series)
            code = np.array([names.index(r[0]) for r in flat], np.int64)
            got = P._split_candidates_columnar(np.arange(len(flat)), code, names, pa.array([r[1] for r in flat], pa.date32()),
                                               pa.array([r[2] for r in flat], pa.float64()), pa.array([r[3] for r in flat], pa.string()))
            self.assertEqual(got, ref, "trial %d" % trial)


if __name__ == "__main__":
    unittest.main()
