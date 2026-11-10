"""Options leg-level accounting (protocol v16): every leg recorded, reconciled, costed and liquidity-measured without look-ahead."""

import copy
import gzip
import csv
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

from india_quant.options import chain as OC  # noqa: E402
from india_quant.options import sim as OS  # noqa: E402
from india_quant.options.sim import Leg, Structure  # noqa: E402
from india_quant.research import options_check as K  # noqa: E402
from india_quant.research import runner as R  # noqa: E402
from test_options import D0, rows_for, weekdays  # noqa: E402

SLIP = 100.0


class Base(unittest.TestCase):
    def setUp(self):
        self.days = weekdays(D0, 20)
        self.exp = self.days[-1]
        self.flat = [20000.0] * 20
        self.condor = [Leg(20500.0, "CE", -1), Leg(21000.0, "CE", 1), Leg(19500.0, "PE", -1), Leg(19000.0, "PE", 1)]

    def chain(self, path=None, **kw):
        return OC.Chain(rows_for(self.days, path or self.flat, [self.exp], lot=50, **kw))

    def trade(self, legs, ch=None, slip=SLIP, **kw):
        a = dict(label="x", expiry=self.exp, legs=legs, forward=20000.0, exit_left=1)
        a.update(kw)
        ch = ch or self.chain()
        t = OS.run_structure(ch, "NIFTY", self.days, 0, Structure(**a), slip)
        if isinstance(t, dict):
            t.update(symbol="NIFTY", signal_date=self.days[0])
        return t, ch


class Records(Base):
    def test_single_leg(self):
        t, ch = self.trade([Leg(20000.0, "CE", 1)])
        self.assertEqual(len(t["legs"]), 1)
        g = t["legs"][0]
        for f in ("contract", "underlying", "expiry", "strike", "option_type", "side", "lot", "qty_ordered", "qty_filled",
                  "entry_fill", "entry_date", "exit_fill", "exit_date", "entry_costs", "exit_costs", "entry_slippage",
                  "gross", "net", "open_qty", "fill_status"):
            self.assertIn(f, g)
        self.assertEqual(g["contract"], "NIFTY-20000-CE-%s" % self.exp)
        self.assertEqual((g["side"], g["qty_ordered"], g["qty_filled"], g["open_qty"]), ("BUY", 50, 50, 0))
        self.assertTrue(K.reconcile([t])["clean"])
        self.assertTrue(K.audit_fills([t], ch, SLIP)["clean"])

    def test_multi_leg_spread_sums_to_the_trade(self):
        t, ch = self.trade(self.condor)
        self.assertEqual([g["side"] for g in t["legs"]], ["SELL", "BUY", "SELL", "BUY"])
        self.assertAlmostEqual(sum(g["gross"] for g in t["legs"]), t["gross"], places=1)
        self.assertAlmostEqual(sum(g["costs"] for g in t["legs"]), t["costs"], places=1)
        self.assertAlmostEqual(sum(g["net"] for g in t["legs"]), t["net"], places=1)
        self.assertEqual(K.reconcile([t])["by_problem"], {})
        self.assertEqual(K.audit_fills([t], ch, SLIP)["by_problem"], {})

    def test_early_exit_at_the_open(self):
        t, ch = self.trade(self.condor, profit_take=0.05)
        self.assertEqual(t["exit_why"], "profit take")
        self.assertTrue(all(g["exit_time"] == "open" and g["exit_priced_by"] == OS.OPEN_TRADED for g in t["legs"]))
        self.assertTrue(K.audit_fills([t], ch, SLIP)["clean"] and K.reconcile([t])["clean"])

    def test_planned_exit_near_expiry_at_the_close(self):
        t, ch = self.trade(self.condor)
        self.assertEqual(t["exit_why"], "planned")
        self.assertTrue(all(g["exit_time"] == "close" and g["exit_date"] == str(self.days[-2]) for g in t["legs"]))

    def test_stale_leg_priced_by_rule_and_audited(self):
        d = self.days[-2]
        rows = rows_for(self.days, self.flat, [self.exp], lot=50, skip={(d, self.exp, 19500.0, "PE")})
        for r in rows:
            if r["date"] == d and r["strike"] == 19500.0 and r["option_type"] == "PE":
                r["settle"] = r["close"] * 3
        ch = OC.Chain(rows)
        t, _ = self.trade(self.condor, ch=ch)
        stale = [g for g in t["legs"] if g["exit_priced_by"] == OS.STALE]
        self.assertEqual(len(stale), 1)
        self.assertTrue(K.audit_fills([t], ch, SLIP)["clean"])

    def test_two_lot_leg_is_costed_on_both_lots(self):
        """The engine used to cost a leg on one lot whatever its quantity (latent: every strategy trades one lot a leg)."""
        one, _ = self.trade([Leg(20000.0, "CE", 1)])
        two, _ = self.trade([Leg(20000.0, "CE", 2)])
        self.assertEqual(two["legs"][0]["qty_filled"], 100)
        a, b = one["legs"][0]["entry_costs"], two["legs"][0]["entry_costs"]
        self.assertEqual(a["brokerage"], b["brokerage"])                # Rs 20 an order, whatever the quantity
        for c in ("exchange", "sebi", "stamp"):                          # every value-based charge doubles
            self.assertAlmostEqual(b[c], 2 * a[c], places=5)
        self.assertGreater(two["costs"], one["costs"])
        self.assertTrue(K.reconcile([two])["clean"])                   # and the engine's total equals the reference


class Reconciliation(Base):
    def setUp(self):
        super().setUp()
        self.t, self.ch = self.trade(self.condor)

    def broken(self, fn):
        t = copy.deepcopy(self.t)
        fn(t)
        return K.reconcile([t])["by_problem"]

    def test_missing_leg(self):
        self.assertIn("legs missing or extra", self.broken(lambda t: t["legs"].pop()))

    def test_partial_fill(self):
        def f(t):
            t["legs"][1].update(qty_filled=25, qty_exited=25)
        self.assertIn("partial fill", self.broken(f))

    def test_rejected_leg_left_unmatched(self):
        def f(t):
            t["legs"][0].update(qty_exited=0, open_qty=50)
        self.assertIn("unclosed short leg", self.broken(f))

    def test_cost_counted_twice(self):
        def f(t):
            t["costs"] += t["legs"][0]["costs"]
        self.assertIn("legs' costs differ from the trade's (omitted or counted twice)", self.broken(f))

    def test_cost_omitted(self):
        def f(t):
            t["legs"][2]["exit_costs"] = {k: 0.0 for k in t["legs"][2]["exit_costs"]}
        self.assertIn("leg costs differ from the reference", self.broken(f))

    def test_pnl_mismatch(self):
        def f(t):
            t["legs"][3]["gross"] += 500.0
        self.assertIn("legs' gross differs from the trade's", self.broken(f))

    def test_max_loss_enforced(self):
        self.assertIn("risk differs from the structure's largest loss", self.broken(lambda t: t.update(risk=t["risk"] * 0.5)))
        self.assertIn("unlimited loss: a short call is not covered", self.broken(lambda t: t["legs"].pop(1)))

    def test_no_legs(self):
        self.assertIn("no leg records", self.broken(lambda t: t.pop("legs")))

    def test_fill_audit_catches_a_better_price(self):
        t = copy.deepcopy(self.t)
        t["legs"][0]["entry_price"] *= 1.2                              # sold above the contract's open
        self.assertIn("entry is not the contract's open", K.audit_fills([t], self.ch, SLIP)["by_problem"])


class Liquidity(Base):
    def test_measured_on_the_decision_session_not_the_order_session(self):
        """Volume on the entry session is huge, on the decision session tiny: the measure must see the tiny one."""
        rows = rows_for(self.days, self.flat, [self.exp], lot=50, contracts=500)
        for r in rows:
            if r["date"] == self.days[0]:
                r["contracts"] = 20                                     # decision session (signal day)
            if r["date"] == self.days[1]:
                r["contracts"] = 1000000                                # entry session: unknown when the order is placed
        ch = OC.Chain(rows)
        t, _ = self.trade([Leg(20000.0, "CE", 1)], ch=ch)
        g = t["legs"][0]
        self.assertEqual(g["entry_decision_contracts"], 20)
        self.assertEqual(g["entry_contracts"], 1000000)
        lq = K.liquidity([t], min_contracts=100)
        self.assertEqual(lq["flags"].get("below the strategy's min_contracts"), 1)
        self.assertEqual(lq["flags"].get("participation over 1 %"), 1)

    def test_unfillable_and_untraded(self):
        rows = rows_for(self.days, self.flat, [self.exp], lot=50, contracts=500)
        for r in rows:
            if r["date"] == self.days[0] and r["strike"] == 20000.0 and r["option_type"] == "CE":
                r["contracts"] = 0
        ch = OC.Chain(rows)
        t, _ = self.trade([Leg(20000.0, "CE", 3)], ch=ch)
        lq = K.liquidity([t])
        self.assertEqual(lq["flags"].get("decision session had no trades"), 1)
        self.assertEqual(lq["flags"].get("more lots than the decision session traded"), 1)
        self.assertEqual(lq["spreads"], "not measurable: no bid/ask history")

    def test_liquidity_is_report_only(self):
        t, _ = self.trade([Leg(20000.0, "CE", 1)], ch=OC.Chain(rows_for(self.days, self.flat, [self.exp], lot=50, contracts=2)))
        self.assertTrue(K.reconcile([t])["clean"])                      # a liquidity flag never fails reconciliation


class Persistence(Base):
    def test_legs_saved_beside_the_trades_file_and_trades_file_unchanged(self):
        t, _ = self.trade(self.condor)
        t.update(strategy="x@1")
        d = tempfile.mkdtemp()
        path, _ = R.save_trades(d, "x", [t])
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            header = next(csv.reader(fh))
        self.assertNotIn("legs", header)                                # the trades file's columns are as before
        with gzip.open(path.replace(".csv.gz", "_legs.csv.gz"), "rt", encoding="utf-8") as fh:
            legs = list(csv.DictReader(fh))
        self.assertEqual(len(legs), 4)
        self.assertEqual({g["contract"] for g in legs}, {g["contract"] for g in t["legs"]})


if __name__ == "__main__":
    unittest.main()
