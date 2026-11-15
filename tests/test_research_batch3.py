"""Research batch 3 (research/PREREGISTRATION_BATCH3.md): the v2 scanner setups read the as-traded close for their
minimum price (no look-ahead through split adjustment), appending future data never changes a past trade, the v2
versions are locked beside v1, and the historical news archive (india_quant.news.history_gdelt) filters and dates its
records without look-ahead. Market fixtures are synthetic (india_quant.research.synthetic)."""

import datetime as dt
import io
import json
import unittest
import zipfile

from india_quant.news import history_gdelt as G
from india_quant.research import causality as C
from india_quant.research import runner as R
from india_quant.research import synthetic as Y
from india_quant.strategy import library as L
from india_quant.strategy import registry

V2 = ("breakout_20d", "bull_flag", "reclaim_ma20", "oversold", "oversold_bounce")


def market_with_raw(scale=2.0, **kw):
    """The look-ahead suite's synthetic market, with an as-traded close on every bar (here a constant multiple of the
    adjusted close, as if a later 1:2 split had halved the adjusted history)."""
    a = dict(seed=20261105, stocks=12, event_prob=0.015)
    a.update(kw)
    ds = Y.market_dataset(Y.Market(**a))[0]
    for bl in ds.bars.values():
        for b in bl:
            b["cr"] = b["c"] * scale
    return ds


class MinPriceV2(unittest.TestCase):
    def _bars(self, closes, cr):
        return [{"d": dt.date(2024, 1, 1) + dt.timedelta(days=n), "o": c, "h": c * 1.01, "l": c * 0.99, "c": c, "v": 1000,
                 "u": True, "rank": 1, "cr": cr} for n, c in enumerate(closes)]

    def _breakout(self, cr):
        closes = [40.0 + (n % 5) * 0.1 for n in range(80)] + [45.0]           # a 20-day closing-high breakout at 45
        bars = self._bars(closes, cr)
        return bars, len(bars) - 1

    def test_v2_reads_the_as_traded_close(self):
        s1, s2 = L.SETUPS["breakout_20d"](), L.SETUPS_V2["breakout_20d"]()
        bars, i = self._breakout(cr=90.0)                    # adjusted 45 (< Rs 50), as traded 90 (a later 1:2 split)
        self.assertIsNone(s1.signal_at(i, bars, s1.prepare(bars, {}), {}))       # v1: refused on the adjusted price
        self.assertIsNotNone(s2.signal_at(i, bars, s2.prepare(bars, {}), {}))    # v2: the price that really traded
        bars, i = self._breakout(cr=40.0)
        self.assertIsNone(s2.signal_at(i, bars, s2.prepare(bars, {}), {}))

    def test_a_bar_without_an_as_traded_close_gives_no_signal(self):
        s2 = L.SETUPS_V2["breakout_20d"]()
        bars, i = self._breakout(cr=90.0)
        for b in bars:
            del b["cr"]
        self.assertIsNone(s2.signal_at(i, bars, s2.prepare(bars, {}), {}))

    def test_every_v2_setup_passes_the_price_scale_audit(self):
        protocol, _ = R.load_protocol()
        ds = market_with_raw()
        for k in V2:
            r = C.audit(L.SETUPS_V2[k](), ds, protocol)
            self.assertNotIn("price scale", r["by_test"], (k, r["shown"][:2]))

    def test_appending_future_data_never_changes_a_past_trade(self):
        protocol, _ = R.load_protocol()
        ds = market_with_raw()
        for k in ("breakout_20d", "oversold"):
            problems, n = C.engine_prefix(L.SETUPS_V2[k](), ds, protocol, R.run)
            self.assertEqual(problems, [], k)
            self.assertGreater(n, 10, k)                     # trades were actually compared

    def test_v2_differs_from_v1_only_in_the_minimum_price_rule(self):
        for k in V2:
            a, b = L.SETUPS[k].DEFINITION, L.SETUPS_V2[k].DEFINITION
            self.assertEqual((a.params, a.exit, a.stop, a.kind, a.timeframe), (b.params, b.exit, b.stop, b.kind, b.timeframe))
            self.assertEqual((a.version, b.version), ("1", "2"))


class Registry(unittest.TestCase):
    def test_v1_and_v2_are_both_locked(self):
        lock = json.loads(registry.LOCK.read_text(encoding="utf-8"))
        for k in V2 + ("opt_bull_put_spread",):
            self.assertIn(k + "@1", lock)
            self.assertIn(k + "@2", lock)
        self.assertEqual(registry.check(), [])

    def test_opt_bull_put_spread_v2_has_the_v1_rules(self):
        a = registry.REGISTRY["opt_bull_put_spread@1"].DEFINITION
        b = registry.REGISTRY["opt_bull_put_spread@2"].DEFINITION
        self.assertEqual((a.params, a.entry, a.exit, a.stop), (b.params, b.entry, b.exit, b.stop))
        self.assertNotEqual(a.fingerprint(), b.fingerprint())

    def test_the_v1_rejections_stay_in_the_history(self):
        for k in V2 + ("opt_bull_put_spread",):
            h = registry.history(k)
            self.assertIn("REJECTED", [e["status"] for e in h if e.get("version", "1") == "1"])


class FundUnits(unittest.TestCase):
    """Protocol v20: fund units (ISIN INF...) are not stocks and never enter liquid200."""

    def test_fund_units_are_read_from_any_isin(self):
        import tempfile
        from pathlib import Path
        import pyarrow as pa
        import pyarrow.parquet as pq
        from india_quant.research import data as D
        root = Path(tempfile.mkdtemp())
        (root / "processed").mkdir()
        pq.write_table(pa.table({"symbol": ["RELIANCE", "GOLDBETA", "LIQUIDBEES", "ODD"],
                                 "isins": ["INE002A01018", "INF789F01059|INF789F1AUX7", "INF732E01037", "INE111|INF222"]}),
                       root / "processed" / "instruments_cash.parquet")
        self.assertEqual(D.fund_units(root), {"GOLDBETA", "LIQUIDBEES", "ODD"})

    def test_the_protocol_requires_the_exclusion_and_is_locked(self):
        protocol, _ = R.load_protocol()                     # raises if the file differs from its lock
        self.assertTrue(protocol["universe"].get("exclude_fund_units"))
        self.assertIn("20", protocol["changes"])

    def test_a_revision_runs_the_version_it_names(self):
        import inspect
        src = inspect.getsource(R.revise)
        self.assertIn("version=ver", src)
        self.assertEqual(registry.get("breakout_20d", "1").definition.version, "1")


def _gkg_zip(rows):
    """A SYNTHETIC GKG 1.0 day file (the real column layout, invented content)."""
    lines = ["DATE\tNUMARTS\tCOUNTS\tTHEMES\tLOCATIONS\tPERSONS\tORGANIZATIONS\tTONE\tCAMEOEVENTIDS\tSOURCES\tSOURCEURLS"]
    lines += ["\t".join(r) for r in rows]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("20230801.gkg.csv", "\n".join(lines) + "\n")
    return buf.getvalue()


IN = "1#India#IN#IN#20#77#IN"
US = "1#United States#US#US#38#-97#US"


class GdeltArchive(unittest.TestCase):
    def setUp(self):
        from india_quant.news.entities import EntityResolver
        self.r = EntityResolver()
        self.r.add("Testco Industries Limited", "TESTCO")
        self.r.add("Pfizer Limited", "PFIZER")
        self.r.add("Aaron Limited", "AARON")

    def row(self, orgs, loc=IN, src="moneycontrol.com", themes="ECON_EARNINGSREPORT;"):
        return ["20230801", "1", "", themes, loc, "", orgs, "-2.5,1,3", "", src, "https://example.invalid/a"]

    def test_an_indian_article_about_a_listed_company_is_kept(self):
        recs = G.parse_day(_gkg_zip([self.row("testco industries;reserve bank of india")]), self.r)
        self.assertEqual(len(recs), 1)
        self.assertEqual((recs[0]["symbols"], recs[0]["regulators"], recs[0]["groups"]), (["TESTCO"], ["RBI"], ["earnings"]))

    def test_foreign_context_or_outlet_is_dropped(self):
        self.assertEqual(G.parse_day(_gkg_zip([self.row("pfizer", loc=US)]), self.r), [])
        self.assertEqual(G.parse_day(_gkg_zip([self.row("pfizer", src="marketscreener.com")]), self.r), [])

    def test_short_one_word_names_are_not_matched(self):
        self.assertEqual(G.parse_day(_gkg_zip([self.row("aaron")]), self.r), [])

    def test_availability_lag_prevents_look_ahead(self):
        self.assertEqual(G.available_on(dt.date(2023, 8, 1)), dt.date(2023, 8, 3))

    def test_theme_groups(self):
        self.assertEqual(G.groups_of(["TAX_FNCACT_CEO"]), ["other"])           # GDELT taxonomy, not tax or legal
        self.assertEqual(G.groups_of(["ARREST", "ECON_MERGER"]), ["deals", "legal_regulatory"])


if __name__ == "__main__":
    unittest.main()
