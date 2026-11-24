"""Fix plan B15: exchange margins from NSE's SPAN file (research/span.py), on a tiny hand-made file."""

import datetime as dt
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from india_quant.research import span as S


def _ra(vals):
    return "<ra><r>1</r>%s<d>0</d></ra>" % "".join("<a>%s</a>" % v for v in vals)


def _opt(o, k, p, d, vals):
    return "<opt><cId>1</cId><o>%s</o><k>%s</k><p>%s</p><d>%s</d>%s</opt>" % (o, k, p, d, _ra(vals))


UP = [0, 0, -100, -100, 100, 100, -200, -200, 200, 200, -300, -300, 300, 300, -500, 500]     # a long future's losses
PUT_ATM = [5, 5, 60, 60, -50, -50, 120, 120, -90, -90, 180, 180, -120, -120, 300, -150]    # loss of a long ATM put
PUT_LOW = [2, 2, 30, 30, -20, -20, 70, 70, -35, -35, 110, 110, -45, -45, 220, -60]         # a lower-strike put
XML = """<?xml version="1.0"?><spanFile><definitions/><pointInTime>
<clearingOrg>
<ccDef><cc>NIFTY</cc>
<dSpread><spread>1</spread><chargeMeth>F</chargeMeth><rate><r>1</r><val>10.0</val></rate>
<pLeg><cc>NIFTY</cc><pe>20261123</pe><rs>A</rs><i>1</i></pLeg><pLeg><cc>NIFTY</cc><pe>20261229</pe><rs>B</rs><i>1</i></pLeg>
</dSpread></ccDef>
<ccDef><cc>OTHER</cc></ccDef>
<phyPf><pfCode>NIFTY</pfCode><phy><cId>1</cId><p>1000.0</p></phy></phyPf>
<futPf><pfCode>NIFTY</pfCode>
<fut><pe>20261123</pe><p>1001.0</p>%s</fut><fut><pe>20261229</pe><p>1005.0</p>%s</fut></futPf>
<oopPf><pfCode>NIFTY</pfCode><series><pe>20261123</pe>%s%s</series></oopPf>
<oopPf><pfCode>OTHER</pfCode><series><pe>20261123</pe>%s</series></oopPf>
</clearingOrg></pointInTime></spanFile>""" % (_ra(UP), _ra(UP), _opt("P", "1000.00", "20", "-0.5", PUT_ATM),
                                              _opt("P", "950.00", "8", "-0.25", PUT_LOW),
                                              _opt("P", "1000.00", "1", "-0.5", PUT_ATM))


def _leg(kind, units, strike=None, expiry="20261123"):
    return {"underlying": "NIFTY", "kind": kind, "expiry": expiry, "strike": strike, "units": units}


class Span(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.span = S.parse(XML.encode(), underlyings=("NIFTY",))

    def test_only_the_wanted_underlying_is_read(self):
        s = self.span["NIFTY"]
        self.assertEqual(s["spot"], 1000.0)
        self.assertEqual(set(s["fut"]), {"20261123", "20261229"})
        self.assertEqual(set(s["opt"]), {("20261123", "P", 1000.0), ("20261123", "P", 950.0)})
        self.assertEqual(s["spreads"], [(10.0, "20261123", "20261229")])
        self.assertNotIn("OTHER", self.span)

    def test_a_short_put_is_its_worst_scenario_plus_exposure(self):
        m = S.margin([_leg("P", -10, 1000)], self.span)
        self.assertEqual(m["scan"], 1500.0)                    # -10 x -150 (scenario 16, the far up move... loss on short)
        self.assertEqual(m["worst_scenario"], {"NIFTY": 16})
        self.assertEqual(m["exposure"], 200.0)                  # 2 % of 10 x 1000
        self.assertEqual(m["total"], 1700.0)
        self.assertEqual(m["premium_net"], -200.0)

    def test_the_hedge_offsets_the_short_leg(self):
        naked = S.margin([_leg("P", -10, 1000)], self.span)["scan"]
        spread = S.margin([_leg("P", -10, 1000), _leg("P", 10, 950)], self.span)
        # per scenario: 10 x (PUT_LOW - PUT_ATM); the worst is scenario 16: 10 x (-60 + 150) = 900
        self.assertEqual(spread["scan"], 900.0)
        self.assertLess(spread["scan"], naked)
        self.assertEqual(spread["exposure"], 200.0)             # exposure on the short leg only

    def test_futures_pay_exposure_either_side_and_a_calendar_spread_is_charged(self):
        long_ = S.margin([_leg("FUT", 10)], self.span)
        self.assertEqual((long_["scan"], long_["exposure"]), (5000.0, 200.0))
        cal = S.margin([_leg("FUT", 10), _leg("FUT", -10, expiry="20261229")], self.span)
        self.assertEqual(cal["scan"], 0.0)                      # the two arrays cancel
        self.assertEqual(cal["spread_charge"], 100.0)           # 10 units of delta spread x 10
        self.assertEqual(cal["exposure"], 400.0)

    def test_a_contract_missing_from_the_file_is_refused(self):
        with self.assertRaises(S.SpanError):
            S.margin([_leg("P", -10, 900)], self.span)

    def test_the_simulator_estimate_uses_the_paper_broker_rule(self):
        cfg = {"margin_pct": {"futures": 15.0, "options_short_naked": 20.0, "cash_short": 100.0}}
        self.assertEqual(S.simulator_estimate([_leg("P", -10, 1000)], self.span, cfg), 10 * (20 + 200))
        self.assertEqual(S.simulator_estimate([_leg("P", -10, 1000), _leg("P", 10, 950)], self.span, cfg), 10 * (20 + 50))
        self.assertEqual(S.simulator_estimate([_leg("FUT", 10)], self.span, cfg), 10 * 1001 * 0.15)

    def test_fetch_keeps_the_zip_once_and_refuses_what_is_not_a_zip(self):
        home = Path(tempfile.mkdtemp())
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("nsccl.20261119.s.spn", XML)
        calls = []

        class R:
            def __init__(self, b):
                self.b = b

            def read(self):
                return self.b
        p = S.fetch(dt.date(2026, 11, 19), home, opener=lambda req, timeout: calls.append(req.full_url) or R(buf.getvalue()))
        self.assertTrue(p.exists())
        self.assertIn("nsccl.20261119.s.zip", calls[0])
        S.fetch(dt.date(2026, 11, 19), home, opener=lambda req, timeout: calls.append(1) or R(b""))
        self.assertEqual(len(calls), 1)                         # cached
        with self.assertRaises(S.SpanError):
            S.fetch(dt.date(2026, 11, 20), home, opener=lambda req, timeout: R(b"<html>not found</html>"))
        n = {"i": 0}

        def flaky(req, timeout):                                # offline twice, as a PC that has just woken
            n["i"] += 1
            if n["i"] < 3:
                raise OSError("getaddrinfo failed")
            return R(buf.getvalue())
        self.assertTrue(S.fetch(dt.date(2026, 11, 23), home, opener=flaky, sleep=lambda s: None).exists())
        self.assertEqual(n["i"], 3)
        self.assertIn(("20261123", "P", 1000.0), S.parse(p, underlyings=("NIFTY",))["NIFTY"]["opt"])

    def test_report_writes_the_record_and_the_page(self):
        repo = Path(tempfile.mkdtemp())
        span = S.parse(XML.encode(), underlyings=("NIFTY",))
        span["NIFTY"]["opt"].update({("20261123", "C", 1000.0): {"p": 20.0, "d": 0.5, "ra": [0.0] * 16},
                                     ("20261123", "C", 950.0): {"p": 60.0, "d": 0.8, "ra": [0.0] * 16}})
        old = S.STEP["NIFTY"]
        S.STEP["NIFTY"] = 12.5                                  # 4 steps = 50: the hand-made strikes
        try:
            doc = S.report(dt.date(2026, 11, 19), repo=repo, span=span)
        finally:
            S.STEP["NIFTY"] = old
        self.assertTrue((repo / "research" / "forward" / "span_2026-11-19.json").exists())
        self.assertIn("simulator error", (repo / "research" / "SPAN_MARGINS.md").read_text(encoding="utf-8"))
        names = {r["structure"] for r in doc["structures"]}
        self.assertIn("NIFTY bull put spread", names)
        bps = next(r for r in doc["structures"] if r["structure"] == "NIFTY bull put spread")
        self.assertEqual(bps["scan"], 65 * 90.0)                # one lot of 65, the hedged worst case above
        json.dumps(doc)


if __name__ == "__main__":
    unittest.main()
