"""Phase 6: the ledger, the paper broker, the risk engine, and how they fail."""

import ast
import datetime as dt
import glob
import os
import random
import shutil
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from india_quant import calendar as cal  # noqa: E402
from india_quant import costs, safety  # noqa: E402
from india_quant.options import greeks as G  # noqa: E402
from india_quant.paper import matching as M  # noqa: E402
from india_quant.paper.broker import PaperBroker  # noqa: E402
from india_quant.paper.ledger import Ledger, LedgerDamaged  # noqa: E402
from india_quant.paper.models import Instrument, InvalidContract, OrderRequest as OR, Quote  # noqa: E402
from india_quant.risk import engine as RE  # noqa: E402

IST = cal.ist()
DAY = dt.date(2026, 11, 2)     # a Monday, NSE open
OPEN = dt.datetime(2026, 11, 2, 10, 0, tzinfo=IST)
REL = Instrument("RELIANCE", "cash", sector="ENERGY")
TCS = Instrument("TCS", "cash", sector="IT")
INFY = Instrument("INFY", "cash", sector="IT")
FUT = Instrument("NIFTY", "futures", lot=65, expiry=dt.date(2026, 11, 24), sector="INDEX")
BANK = Instrument("BANKNIFTY", "futures", lot=30, expiry=dt.date(2026, 11, 24), sector="INDEX")
CE1 = Instrument("NIFTY", "options", lot=65, expiry=dt.date(2026, 11, 24), strike=26000.0, option_type="CE", sector="INDEX")
CE2 = Instrument("NIFTY", "options", lot=65, expiry=dt.date(2026, 11, 24), strike=26500.0, option_type="CE", sector="INDEX")


def at(sec=0, base=OPEN):
    return base + dt.timedelta(seconds=sec)


def q(inst, sec, last=1000.0, spread=1.0, size=100000, base=OPEN, **kw):
    a = dict(instrument_id=inst.id, ts=at(sec, base), last=last, bid=last - spread / 2, ask=last + spread / 2,
             bid_size=size, ask_size=size, volume=10 ** 7)
    a.update(kw)
    return Quote(**a)


class Base(unittest.TestCase):
    capital = 1000000.0

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "ledger.sqlite")
        self.b = self.broker()
        self.b.set_capital(self.capital, at(-60))

    def tearDown(self):
        for x in getattr(self, "opened", []):
            x.ledger.close()
        shutil.rmtree(self.tmp)

    def broker(self, **kw):
        b = PaperBroker(self.path, **kw)
        self.opened = getattr(self, "opened", []) + [b]
        return b

    def buy(self, coid="o1", inst=REL, qty=10, stop=980.0, **kw):
        return OR(coid, inst, "BUY", qty, stop_loss=stop, **kw)

    def enter(self, coid="o1", inst=REL, qty=10, stop=980.0, last=1000.0, sec=0, **kw):
        """Quote, order, later quote: a filled position. -> seconds used."""
        self.b.on_quote(q(inst, sec, last))
        r = self.b.submit(self.buy(coid, inst, qty, stop, **kw), at(sec))
        self.assertEqual(r.status, "ACCEPTED", r.reasons)
        self.b.on_quote(q(inst, sec + 1, last))
        return sec + 1


class Fills(Base):
    def test_a_market_buy_pays_the_ask_plus_slippage_on_the_tick_against_you(self):
        self.enter()
        o = self.b.state.orders["o1"]
        self.assertEqual(o["status"], "FILLED")
        price = o["value"] / o["filled"]
        self.assertGreaterEqual(price, 1000.5 * (1 + 3 / 1e4))
        self.assertAlmostEqual(price / 0.05, round(price / 0.05))

    def test_a_market_sell_pays_the_bid_less_slippage(self):
        self.enter()
        self.b.submit(OR("x", REL, "SELL", 10), at(2))
        self.b.on_quote(q(REL, 3))
        o = self.b.state.orders["x"]
        self.assertLessEqual(o["value"] / o["filled"], 999.5 * (1 - 3 / 1e4))

    def test_latency_no_fill_on_a_quote_before_the_order_is_live(self):
        self.b.on_quote(q(REL, 0))
        self.b.submit(self.buy(), at(0))
        early = q(REL, 0.2)
        self.assertEqual(self.b.on_quote(early), [])
        self.assertEqual(self.b.state.orders["o1"]["filled"], 0)
        self.assertEqual(len(self.b.on_quote(q(REL, 0.6))), 1)

    def test_a_resting_limit_does_not_fill_on_a_touch(self):
        self.b.on_quote(q(REL, 0, 1000.0))
        self.assertEqual(self.b.submit(self.buy(price=990.0, order_type="LIMIT"), at(0)).status, "ACCEPTED")
        self.b.on_quote(q(REL, 1, 1000.0))
        self.assertTrue(self.b.state.orders["o1"]["rested"])
        self.assertEqual(self.b.on_quote(q(REL, 2, 990.0, spread=0.2, volume=10 ** 7 + 1000)), [])     # touched
        self.assertEqual(self.b.state.orders["o1"]["filled"], 0)
        fills = self.b.on_quote(q(REL, 3, 989.0, spread=0.2, volume=10 ** 7 + 2000))                   # traded through
        self.assertEqual(fills[0]["payload"]["price"], 990.0)

    def test_a_resting_limit_gets_only_a_share_of_what_traded_since_the_last_quote(self):
        self.b.on_quote(q(REL, 0, 1000.0))
        self.b.submit(self.buy(qty=100, price=990.0, order_type="LIMIT"), at(0))
        self.b.on_quote(q(REL, 1, 1000.0))
        f = self.b.on_quote(q(REL, 2, 989.0, spread=0.2, volume=10 ** 7 + 1000))         # 2 % of 1,000 traded
        self.assertEqual(f[0]["payload"]["qty"], 20)
        self.assertEqual(self.b.state.orders["o1"]["status"], "PARTIAL")
        self.assertEqual(self.b.on_quote(q(REL, 3, 989.0, spread=0.2, volume=10 ** 7 + 1000)), [])     # nothing new traded

    def test_a_marketable_limit_never_pays_more_than_its_limit(self):
        self.b.on_quote(q(REL, 0, 1000.0))
        self.b.submit(self.buy(price=1000.5, order_type="LIMIT"), at(0))
        f = self.b.on_quote(q(REL, 1, 1000.0))
        self.assertLessEqual(f[0]["payload"]["price"], 1000.5)

    def test_a_stop_triggers_and_a_gap_fills_at_the_worse_price(self):
        self.enter()
        self.assertEqual(self.b.submit(OR("st", REL, "SELL", 10, order_type="STOP", trigger=980.0), at(2)).status, "ACCEPTED")
        self.assertEqual(self.b.on_quote(q(REL, 3, 985.0)), [])
        f = self.b.on_quote(q(REL, 4, 950.0))                           # gapped through 980
        self.assertLess(f[0]["payload"]["price"], 950.0)
        self.assertTrue(self.b.state.orders["st"]["triggered"])

    def test_partial_fills_add_up_and_brokerage_is_per_order(self):
        self.b.on_quote(q(REL, 0, 1000.0, size=1000000))
        self.assertEqual(self.b.submit(self.buy(qty=100, product="MIS"), at(0)).status, "ACCEPTED")
        f1 = self.b.on_quote(q(REL, 1, 1000.0, size=300))               # 10 % of 300
        self.assertEqual(f1[0]["payload"]["qty"], 30)
        self.b.on_quote(q(REL, 2, 1000.0, size=300))
        f3 = self.b.on_quote(q(REL, 3, 1000.0, size=1000000))
        self.assertEqual(f3[0]["payload"]["qty"], 40)
        o = self.b.state.orders["o1"]
        self.assertEqual((o["filled"], o["status"]), (100, "FILLED"))
        whole = costs.order_costs("cash_intraday", DAY, "buy", o["value"]).total
        self.assertAlmostEqual(o["costs"], whole, places=2)               # not Rs 20 three times

    def test_no_liquidity_information_means_no_fill(self):
        self.b.on_quote(q(REL, 0, 1000.0))
        self.b.submit(self.buy(), at(0))
        self.assertEqual(self.b.on_quote(Quote(REL.id, at(1), 1000.0, 999.5, 1000.5)), [])
        self.assertEqual(self.b.state.orders["o1"]["filled"], 0)

    def test_no_book_uses_the_modelled_spread_and_says_so(self):
        self.b.on_quote(q(REL, 0, 1000.0))
        self.b.submit(self.buy(), at(0))
        f = self.b.on_quote(Quote(REL.id, at(1), 1000.0, volume=10 ** 7 + 10 ** 6))
        self.assertTrue(f[0]["payload"]["modelled_spread"])
        self.assertGreater(f[0]["payload"]["price"], 1000.0)

    def test_nothing_fills_beyond_the_price_band(self):
        self.b.on_quote(q(REL, 0, 1000.0))
        self.b.submit(self.buy(), at(0))
        self.assertEqual(self.b.on_quote(q(REL, 1, 1000.0, upper_band=1000.0)), [])

    def test_cancel_and_modify(self):
        self.b.on_quote(q(REL, 0, 1000.0))
        self.b.submit(self.buy(price=900.0, order_type="LIMIT", stop=850.0), at(0))
        self.assertEqual(self.b.modify("o1", at(1), price=901.0), [])
        self.assertEqual(self.b.state.orders["o1"]["price"], 901.0)
        self.assertGreater(self.b.state.orders["o1"]["active_from"], at(1))   # it lost its place
        self.assertTrue(self.b.modify("o1", at(1), price=901.03))             # off the tick
        self.assertTrue(self.b.modify("o1", at(1), qty=0))
        self.assertTrue(self.b.cancel("o1", at(2)))
        self.assertFalse(self.b.cancel("o1", at(3)))
        self.b.on_quote(q(REL, 4, 880.0, volume=10 ** 7 + 10 ** 6))
        self.assertEqual(self.b.state.orders["o1"]["filled"], 0)

    def test_modifying_a_filled_order_is_refused(self):
        self.enter()
        self.assertTrue(self.b.modify("o1", at(5), qty=20))


class Accounting(Base):
    capital = 10000000.0              # one NIFTY lot is about Rs 17 lakh: the limits refuse it on less

    def identity(self, now=None):
        s = self.b.state
        u = self.b.unrealized()
        self.assertAlmostEqual(self.b.equity(now), s.capital + s.total_realized + u - s.total_costs, places=4)

    def test_equity_is_capital_plus_pnl_less_costs(self):
        self.enter()
        self.identity()
        self.b.on_quote(q(REL, 5, 1020.0))
        self.identity()
        self.b.submit(OR("x", REL, "SELL", 4), at(5))
        self.b.on_quote(q(REL, 6, 1020.0))
        self.identity()

    def test_futures_short_flip_and_identity(self):
        self.b.on_quote(q(FUT, 0, 26000.0, spread=1.0))
        r = self.b.submit(OR("s", FUT, "SELL", 65, product="NRML", stop_loss=26100.0), at(0))
        self.assertEqual(r.status, "ACCEPTED", r.reasons)
        self.b.on_quote(q(FUT, 1, 26000.0, spread=1.0))
        self.assertEqual(self.b.state.positions[FUT.id]["qty"], -65)
        self.identity()
        cash_before = self.b.state.cash
        self.b.on_quote(q(FUT, 2, 25900.0))
        self.assertEqual(self.b.state.cash, cash_before)             # futures: no cash moves on a mark
        self.identity()
        self.b.submit(OR("c", FUT, "BUY", 65, product="NRML"), at(2))
        self.b.on_quote(q(FUT, 3, 25900.0))
        self.assertEqual(self.b.state.positions[FUT.id]["qty"], 0)
        self.assertGreater(self.b.state.total_realized, 5000)
        self.identity()

    def test_a_round_trip_costs_what_the_cost_engine_says(self):
        self.enter(product="CNC")
        self.b.submit(OR("x", REL, "SELL", 10, product="CNC"), at(2))
        self.b.on_quote(q(REL, 3))
        a, b = self.b.state.orders["o1"], self.b.state.orders["x"]
        want = costs.round_trip("cash_delivery", DAY, a["value"], b["value"], DAY)[0]
        self.assertAlmostEqual(self.b.state.total_costs, want, places=2)

    def test_settlement_closes_at_the_final_price(self):
        self.b.on_quote(q(FUT, 0, 26000.0))
        self.b.submit(OR("l", FUT, "BUY", 65, product="NRML", stop_loss=25900.0), at(0))
        self.b.on_quote(q(FUT, 1, 26000.0))
        self.b.submit(OR("w", FUT, "SELL", 65, product="NRML", order_type="LIMIT", price=27000.0), at(1))
        self.b.settle_expiry(FUT.id, 26100.0, at(2))
        self.assertEqual(self.b.state.positions[FUT.id]["qty"], 0)
        self.assertEqual(self.b.state.orders["w"]["status"], "EXPIRED")
        self.assertGreater(self.b.state.total_realized, 90 * 65 * 0.9)

    def test_property_random_sessions_keep_every_invariant_and_replay_exactly(self):
        for seed in range(6):
            path = os.path.join(self.tmp, "p%d.sqlite" % seed)
            b = PaperBroker(path, limits=dict(RE.load_limits(), max_open_positions=50, max_participation_pct=100.0,
                                              max_consecutive_losses=10 ** 6, daily_loss_pct=100.0, max_drawdown_pct=100.0,
                                              max_sector_exposure_pct=1000.0, max_gross_exposure_pct=1000.0,
                                              max_risk_per_trade_pct=100.0, max_open_risk_pct=1000.0,
                                              max_group_risk_pct=1000.0))
            self.opened.append(b)
            b.set_capital(10 ** 7, at(-60))
            rng = random.Random(seed)
            px = {REL.id: 1000.0, TCS.id: 3000.0}
            insts = {REL.id: REL, TCS.id: TCS}
            t = 0.0
            for n in range(250):
                t += rng.uniform(0.2, 3.0)
                iid = rng.choice(list(px))
                px[iid] = max(50.0, px[iid] * (1 + rng.gauss(0, 0.002)))
                last = round(px[iid] * 20) / 20
                book_size = rng.choice([None, 50, 500, 10 ** 5])
                b.on_quote(Quote(iid, at(t), last, last - 0.05, last + 0.05, book_size, book_size,
                                 volume=10 ** 6 + n * 1000))
                if rng.random() < 0.35:
                    side = rng.choice(["BUY", "SELL"])
                    otype = rng.choice(["MARKET", "LIMIT", "STOP"])
                    p = round(last * rng.uniform(0.995, 1.005) * 20) / 20
                    stop = last * (0.97 if side == "BUY" else 1.03)
                    stop = round(stop * 20) / 20
                    b.submit(OR("r%d" % n, insts[iid], side, rng.randint(1, 40), order_type=otype, stop_loss=stop,
                                price=p if otype == "LIMIT" else None, trigger=p if otype == "STOP" else None), at(t))
                if rng.random() < 0.05 and b.state.orders:
                    b.cancel(rng.choice(list(b.state.orders)), at(t))
                for o in b.state.orders.values():
                    self.assertLessEqual(o["filled"], o["qty"])
                u = b.unrealized()
                if u is not None and b.equity() is not None:
                    self.assertAlmostEqual(b.equity(), 10 ** 7 + b.state.total_realized + u - b.state.total_costs, places=3)
            # no limit order ever paid worse than its limit
            for e in b.ledger.events("fill"):
                o = b.state.orders[e["payload"]["client_order_id"]]
                if o["order_type"] == "LIMIT":
                    if o["side"] == "BUY":
                        self.assertLessEqual(e["payload"]["price"], o["price"] + 1e-9)
                    else:
                        self.assertGreaterEqual(e["payload"]["price"], o["price"] - 1e-9)
            again = PaperBroker(path, limits=b.limits)
            self.opened.append(again)
            self.assertAlmostEqual(again.state.cash, b.state.cash, places=6)
            self.assertEqual({k: (p["qty"], round(p["avg"], 6)) for k, p in again.state.positions.items()},
                             {k: (p["qty"], round(p["avg"], 6)) for k, p in b.state.positions.items()})
            self.assertEqual({k: (o["status"], o["filled"]) for k, o in again.state.orders.items()},
                             {k: (o["status"], o["filled"]) for k, o in b.state.orders.items()})
            self.assertEqual(again.ledger.verify(), [])


class Risk(Base):
    def reject(self, req, now, contains):
        r = self.b.submit(req, now)
        self.assertEqual(r.status, "REJECTED", r)
        self.assertTrue(any(contains in x for x in r.reasons), r.reasons)
        return r

    def test_an_entry_without_a_stop_is_rejected(self):
        self.b.on_quote(q(REL, 0))
        self.reject(OR("a", REL, "BUY", 10), at(0), "stop_loss")

    def test_a_stop_on_the_wrong_side_is_rejected(self):
        self.b.on_quote(q(REL, 0))
        self.reject(self.buy(stop=1020.0), at(0), "wrong side")

    def test_per_trade_risk(self):
        self.b.on_quote(q(REL, 0))
        self.reject(self.buy(qty=100, stop=800.0), at(0), "risk on this trade")     # 2 % of capital

    def test_individually_fine_trades_cannot_add_up_past_the_portfolio_limit(self):
        names = [Instrument("S%d" % k, "cash", sector="SEC%d" % k) for k in range(5)]
        results = []
        for k, inst in enumerate(names):
            self.b.on_quote(q(inst, k))
            results.append(self.b.submit(OR("t%d" % k, inst, "BUY", 90, order_type="LIMIT", price=990.0,
                                            stop_loss=900.0), at(k)))       # each ~0.81 %: under the 1 % limit
        self.assertEqual([r.status for r in results[:3]], ["ACCEPTED"] * 3)
        self.assertEqual(results[3].status, "REJECTED")                    # the fourth passes 3 % in total
        self.assertTrue(any("total open risk" in x for x in results[3].reasons))

    def test_correlated_group_limit_counts_working_orders(self):
        self.b.on_quote(q(TCS, 0, 1000.0))
        self.b.on_quote(q(INFY, 0, 1000.0))
        self.assertEqual(self.b.submit(OR("a", TCS, "BUY", 100, order_type="LIMIT", price=990.0, stop_loss=900.0), at(0)).status,
                         "ACCEPTED")
        r = self.b.submit(OR("b", INFY, "BUY", 100, order_type="LIMIT", price=990.0, stop_loss=900.0), at(0))
        self.assertEqual(r.status, "ACCEPTED", r.reasons)
        self.reject(OR("c", Instrument("WIPRO", "cash", sector="IT"), "BUY", 1, stop_loss=900.0), at(0), "no quote")
        self.b.on_quote(q(Instrument("WIPRO", "cash", sector="IT"), 1, 1000.0))
        self.reject(OR("d", Instrument("WIPRO", "cash", sector="IT"), "BUY", 30, order_type="LIMIT", price=990.0,
                       stop_loss=900.0), at(1), "correlated group IT")

    def test_sector_concentration(self):
        self.b.on_quote(q(TCS, 0, 1000.0))
        self.reject(OR("a", TCS, "BUY", 400, stop_loss=990.0), at(0), "exposure to IT")   # 40 %

    def test_a_missing_sector_is_a_rejection(self):
        x = Instrument("NOSECTOR", "cash")
        self.b.on_quote(q(x, 0))
        self.reject(OR("a", x, "BUY", 1, stop_loss=990.0), at(0), "missing input: sector_after")

    def test_max_open_positions(self):
        limits = dict(RE.load_limits(), max_open_positions=1)
        b = PaperBroker(os.path.join(self.tmp, "m.sqlite"), limits=limits)
        self.opened.append(b)
        b.set_capital(self.capital, at(-1))
        b.on_quote(q(REL, 0))
        b.on_quote(q(TCS, 0))
        self.assertEqual(b.submit(self.buy("a", REL), at(0)).status, "ACCEPTED")
        r = b.submit(self.buy("b", TCS), at(0))
        self.assertTrue(any("open positions" in x for x in r.reasons))

    def test_margin_and_cash_buffer(self):
        self.b.on_quote(q(FUT, 0, 26000.0))
        self.reject(OR("a", FUT, "BUY", 65 * 4, product="NRML", stop_loss=25990.0), at(0), "futures notional")

    def test_small_account_cannot_trade_a_nifty_lot(self):
        p = os.path.join(self.tmp, "small.sqlite")
        b = PaperBroker(p)
        self.opened.append(b)
        b.set_capital(3000.0, at(-1))
        b.on_quote(q(FUT, 0, 26000.0))
        r = b.submit(OR("a", FUT, "BUY", 65, product="NRML", stop_loss=25990.0), at(0))
        self.assertEqual(r.status, "REJECTED")
        self.assertTrue(any("over the limit" in x or "available" in x for x in r.reasons))

    def test_an_unapproved_strategy_is_rejected_and_an_approved_one_passes(self):
        self.b.on_quote(q(REL, 0))
        self.reject(self.buy("a", strategy="rsi2_trend"), at(0), "not approved")      # REJECTED in the registry
        b = self.broker(strategy_status=lambda s: "PAPER_ACTIVE")
        b.on_quote(q(REL, 0))
        self.assertEqual(b.submit(self.buy("b", strategy="x"), at(0)).status, "ACCEPTED")

    def test_naked_short_option_is_refused_and_a_covered_one_passes(self):
        path = os.path.join(self.tmp, "o.sqlite")
        self.b = PaperBroker(path)
        self.opened.append(self.b)
        self.b.set_capital(10000000.0, at(-1))
        u = 26000.0
        expiry = dt.datetime(2026, 11, 24, 15, 30, tzinfo=IST)

        def px(i, sec):
            t = (expiry - at(sec)).total_seconds() / (365 * 86400)
            return round(G.price("CE", u, i.strike, t, 0.15) * 20) / 20

        for i in (CE1, CE2):
            self.b.on_quote(q(i, 0, px(i, 0), underlying=u))
        self.reject(OR("n", CE1, "SELL", 65, product="NRML"), at(0), "covering long")
        r = self.b.submit(OR("w", CE2, "BUY", 65, product="NRML"), at(0))      # the wing first
        self.assertEqual(r.status, "ACCEPTED", r.reasons)
        self.b.on_quote(q(CE2, 1, px(CE2, 1), underlying=u))
        self.assertEqual(self.b.state.positions[CE2.id]["qty"], 65)
        self.b.on_quote(q(CE1, 1, px(CE1, 1), underlying=u))
        r = self.b.submit(OR("s", CE1, "SELL", 65, product="NRML"), at(1))
        self.assertEqual(r.status, "ACCEPTED", r.reasons)                      # the long 26500 call caps it
        self.b.on_quote(q(CE1, 2, px(CE1, 2), underlying=u))
        self.assertEqual(self.b.state.positions[CE1.id]["qty"], -65)
        self.assertGreater(self.b.state.cash, 10000000.0)                       # a net credit
        self.assertLess(self.b.available(), self.b.state.cash)                  # but the width is blocked
        pos = self.b.state.positions[CE1.id]
        self.assertAlmostEqual(self.b._position_risk(pos), 65 * 500.0)
        # selling the wing now would leave the short naked: that is adding risk, not getting out
        self.b.on_quote(q(CE2, 3, px(CE2, 3), underlying=u))
        r = self.b.submit(OR("bad", CE2, "SELL", 65, product="NRML"), at(3))
        self.assertEqual(r.status, "REJECTED")
        self.assertTrue(any("naked" in x for x in r.reasons), r.reasons)
        # the right order works: the short first, then the wing
        self.assertEqual(self.b.submit(OR("c1", CE1, "BUY", 65, product="NRML"), at(3)).status, "ACCEPTED")
        self.b.on_quote(q(CE1, 4, px(CE1, 4), underlying=u))
        self.assertEqual(self.b.state.positions[CE1.id]["qty"], 0)
        self.assertEqual(self.b.submit(OR("c2", CE2, "SELL", 65, product="NRML"), at(4)).status, "ACCEPTED")

    def test_option_without_an_underlying_is_rejected_for_greeks(self):
        self.b.on_quote(q(CE1, 0, 300.0))
        self.reject(OR("a", CE1, "BUY", 65, product="NRML"), at(0), "missing input: delta_after")

    def test_vega_limit(self):
        limits = dict(RE.load_limits(), max_vega_per_point_pct=0.0001)
        b = PaperBroker(os.path.join(self.tmp, "v.sqlite"), limits=limits)
        self.opened.append(b)
        b.set_capital(self.capital, at(-1))
        b.on_quote(q(CE1, 0, 400.0, underlying=26000.0))
        r = b.submit(OR("a", CE1, "BUY", 65, product="NRML"), at(0))
        self.assertTrue(any("vega" in x for x in r.reasons), r.reasons)

    def test_liquidity_limit(self):
        self.b.on_quote(q(REL, 0, volume=1000))
        self.reject(self.buy(qty=100), at(0), "order size against liquidity")

    def test_cnc_cannot_short_and_lots_and_ticks_are_checked(self):
        self.b.on_quote(q(REL, 0))
        self.reject(OR("a", REL, "SELL", 1, product="CNC", stop_loss=1010.0), at(0), "not held")
        self.b.on_quote(q(FUT, 0, 26000.0))
        self.reject(OR("b", FUT, "BUY", 50, product="NRML", stop_loss=25990.0), at(0), "multiple of the lot")
        self.reject(self.buy("c", price=999.97, order_type="LIMIT"), at(0), "tick")

    def test_the_session_is_enforced(self):
        self.b.on_quote(q(REL, 0))
        self.reject(self.buy("a"), dt.datetime(2026, 11, 2, 8, 0, tzinfo=IST), "outside the session")
        self.reject(self.buy("b"), dt.datetime(2026, 11, 1, 11, 0, tzinfo=IST), "closed")     # a Sunday
        self.reject(self.buy("c"), dt.datetime(2027, 1, 4, 11, 0, tzinfo=IST), "no NSE holiday list")

    def test_no_new_intraday_entry_after_square_off_time(self):
        late = dt.datetime(2026, 11, 2, 15, 20, tzinfo=IST)
        self.b.on_quote(q(REL, 0, base=late))
        self.reject(self.buy("a"), late, "square-off")

    def test_sizing(self):
        self.assertEqual(RE.size_by_risk(100000, 1.0, 1000.0, 980.0), 50)
        self.assertEqual(RE.size_by_risk(100000, 1.0, 26000.0, 25900.0, lot=65), 0)    # a lot risks 6.5 %
        self.assertEqual(RE.size_by_risk(10 ** 7, 1.0, 26000.0, 25900.0, lot=65), 975)
        self.assertEqual(RE.size_by_risk(100000, 1.0, 1000.0, 980.0, max_notional=20000), 20)
        self.assertEqual(RE.size_by_volatility(100000, 1.0, 1000.0, 10.0), 50)
        self.assertEqual(RE.size_by_volatility(100000, 1.0, 1000.0, None), 0)

    def test_the_engine_rejects_an_empty_view_on_every_essential_input(self):
        reasons = RE.check(RE.View(), RE.load_limits())
        self.assertTrue(any("capital" in r for r in reasons))
        reasons = RE.check(RE.View(capital=1000.0, kind="options"), RE.load_limits())
        for k in ("equity", "quote_age", "order_risk", "delta_after", "vega_after", "participation", "day_loss"):
            self.assertTrue(any(k in r for r in reasons), k)


class KillSwitch(Base):
    def test_blocks_entries_cancels_working_entries_and_lets_exits_through(self):
        self.enter("o1")
        self.b.on_quote(q(TCS, 2, 1000.0))
        self.b.submit(self.buy("w", TCS, price=900.0, order_type="LIMIT", stop=800.0), at(2))
        self.b.kill("manual test", at(3))
        self.assertEqual(self.b.state.orders["w"]["status"], "CANCELLED")
        r = self.b.submit(self.buy("n", TCS, qty=1), at(3))
        self.assertTrue(any("kill switch" in x for x in r.reasons))
        self.assertEqual(self.b.submit(OR("x", REL, "SELL", 10), at(3)).status, "ACCEPTED")     # out is never blocked
        self.b.on_quote(q(REL, 4))
        self.assertEqual(self.b.state.positions[REL.id]["qty"], 0)

    def test_survives_a_restart_and_needs_a_reason_to_reset(self):
        self.b.kill("manual test", at(0))
        again = self.broker()
        self.assertEqual(again.state.kill_reason, "manual test")
        with self.assertRaises(ValueError):
            again.reset_kill("", at(1))
        again.reset_kill("reviewed", at(1))
        self.assertIsNone(self.broker().state.kill_reason)

    def test_trips_on_the_daily_loss_limit(self):
        self.enter("o1", qty=100, stop=950.0)                                 # risk ~0.5 %
        self.assertIsNone(self.b.state.kill_reason)
        self.b.on_quote(q(REL, 5, 790.0))                                     # -21,000: over 2 % of capital
        self.assertIn("today's loss", self.b.state.kill_reason)

    def test_trips_on_drawdown_and_on_a_losing_streak(self):
        limits = dict(RE.load_limits(), daily_loss_pct=100.0, max_drawdown_pct=1.0)
        b = PaperBroker(os.path.join(self.tmp, "d.sqlite"), limits=limits)
        self.opened.append(b)
        b.set_capital(self.capital, at(-1))
        b.on_quote(q(REL, 0))
        b.submit(self.buy("a", qty=100, stop=950.0), at(0))
        b.on_quote(q(REL, 1))
        b.on_quote(q(REL, 2, 880.0))
        self.assertIn("drawdown", b.state.kill_reason)
        limits = dict(RE.load_limits(), max_consecutive_losses=2)
        b2 = PaperBroker(os.path.join(self.tmp, "s.sqlite"), limits=limits)
        self.opened.append(b2)
        b2.set_capital(self.capital, at(-1))
        sec = 0
        for k in range(2):
            b2.on_quote(q(REL, sec))
            b2.submit(self.buy("e%d" % k), at(sec))
            b2.on_quote(q(REL, sec + 1))
            b2.submit(OR("x%d" % k, REL, "SELL", 10), at(sec + 1))
            b2.on_quote(q(REL, sec + 2))
            sec += 3
        self.assertIn("in a row", b2.state.kill_reason)

    def test_a_strategy_is_suspended_after_its_losing_streak(self):
        limits = dict(RE.load_limits(), strategy_max_consecutive_losses=2)
        b = PaperBroker(os.path.join(self.tmp, "st.sqlite"), limits=limits, strategy_status=lambda s: "PAPER_ACTIVE")
        self.opened.append(b)
        b.set_capital(self.capital, at(-1))
        sec = 0
        for k in range(2):
            b.on_quote(q(REL, sec))
            b.submit(self.buy("e%d" % k, strategy="alpha"), at(sec))
            b.on_quote(q(REL, sec + 1))
            b.submit(OR("x%d" % k, REL, "SELL", 10, strategy="alpha"), at(sec + 1))
            b.on_quote(q(REL, sec + 2))
            sec += 3
        self.assertIn("alpha", b.state.suspended)
        b.on_quote(q(REL, sec))
        r = b.submit(self.buy("n", strategy="alpha"), at(sec))
        self.assertTrue(any("suspended" in x for x in r.reasons))
        self.assertEqual(b.submit(self.buy("m", strategy="beta"), at(sec)).status, "ACCEPTED")
        b.resume_strategy("alpha", "reviewed", at(sec))
        self.assertEqual(b.submit(self.buy("n2", strategy="alpha", qty=1), at(sec)).status, "ACCEPTED")

    def test_flatten_closes_everything_on_fresh_quotes(self):
        self.enter("o1")
        self.enter("o2", TCS, sec=2)
        ids = self.b.flatten(at(4))
        self.assertEqual(len(ids), 2)
        self.assertEqual(self.b.flatten(at(4)), [])                    # already on their way: nothing doubled
        self.b.on_quote(q(REL, 5))
        self.b.on_quote(q(TCS, 5))
        self.assertEqual(self.b.state.open_positions(), {})


class SquareOff(Base):
    capital = 10000000.0

    def test_mis_is_squared_off_nrml_is_not_and_the_day_closes(self):
        self.enter("o1", product="MIS")
        self.b.on_quote(q(FUT, 2, 26000.0))
        self.assertEqual(self.b.submit(OR("f", FUT, "BUY", 65, product="NRML", stop_loss=25900.0), at(2)).status, "ACCEPTED")
        self.b.on_quote(q(FUT, 3, 26000.0))
        self.b.on_quote(q(REL, 4))
        self.b.submit(OR("w", REL, "BUY", 1, order_type="LIMIT", price=900.0, stop_loss=800.0), at(4))
        late = dt.datetime(2026, 11, 2, 15, 15, tzinfo=IST)
        self.b.on_quote(q(REL, 0, base=late))                          # at the square-off time
        self.assertEqual(self.b.state.orders["w"]["status"], "CANCELLED")
        self.b.on_quote(q(REL, 1, base=late))
        self.assertEqual(self.b.state.positions[REL.id]["qty"], 0)
        self.assertEqual(self.b.state.positions[FUT.id]["qty"], 65)
        n = len(list(self.b.ledger.events("squared_off")))
        self.b.on_quote(q(REL, 2, base=late))
        self.assertEqual(len(list(self.b.ledger.events("squared_off"))), n)     # once a day
        self.b.on_quote(q(FUT, 3, 26000.0, base=late))
        e = self.b.close_day(dt.datetime(2026, 11, 2, 15, 45, tzinfo=IST))
        self.assertEqual(e["kind"], "eod_snapshot")
        self.assertIsNone(self.b.close_day(dt.datetime(2026, 11, 2, 15, 46, tzinfo=IST)))

    def test_no_fresh_quote_at_square_off_is_recorded_not_faked(self):
        self.enter("o1", product="MIS")
        self.b.on_time(dt.datetime(2026, 11, 2, 15, 15, tzinfo=IST))
        self.b.close_day(dt.datetime(2026, 11, 2, 15, 45, tzinfo=IST))
        self.assertEqual(self.b.state.positions[REL.id]["qty"], 10)    # no invented fill
        self.assertEqual(len(list(self.b.ledger.events("system_error"))), 1)

    def test_day_orders_expire(self):
        self.b.on_quote(q(REL, 0))
        self.b.submit(self.buy("w", price=900.0, order_type="LIMIT", product="CNC", stop=850.0), at(0))
        self.b.close_day(dt.datetime(2026, 11, 2, 15, 45, tzinfo=IST))
        self.assertEqual(self.b.state.orders["w"]["status"], "EXPIRED")


class Failures(Base):
    """The directive's failure list: missing data, stale quotes, disconnected feeds, duplicates, partial fills,
    rejections, database interruptions and invalid contracts."""

    def test_missing_market_data_rejects_an_entry(self):
        r = self.b.submit(self.buy(), at(0))
        self.assertEqual(r.status, "REJECTED")
        self.assertTrue(any("quote_age" in x for x in r.reasons), r.reasons)

    def test_stale_quote_rejects_an_entry(self):
        self.b.on_quote(q(REL, 0))
        r = self.b.submit(self.buy(), at(60))
        self.assertTrue(any("stale quote" in x for x in r.reasons), r.reasons)

    def test_a_quote_stale_on_arrival_is_not_used_for_a_fill_or_a_mark(self):
        self.b.on_quote(q(REL, 0))
        self.b.submit(self.buy(), at(0))
        self.assertEqual(self.b.on_quote(q(REL, 1), now=at(120)), [])
        self.assertEqual(self.b.state.orders["o1"]["filled"], 0)
        self.assertEqual(self.b.ignored_quotes["too_old"], 1)
        self.assertEqual(self.b.quotes[REL.id].ts, at(0))

    def test_disconnected_feed_rejects_new_risk_and_stale_positions_make_equity_unknown(self):
        self.enter("o1")
        self.b.on_quote(q(TCS, 1, 1000.0))
        later = at(300)
        self.assertIsNone(self.b.equity(later))
        r = self.b.submit(self.buy("n", TCS), later)
        self.assertEqual(r.status, "REJECTED")
        self.assertTrue(any("outage" in x for x in r.reasons), r.reasons)
        self.assertTrue(any("equity" in x for x in r.reasons), r.reasons)

    def test_an_exit_is_accepted_during_an_outage_but_does_not_fill_on_old_prices(self):
        self.enter("o1")
        self.assertEqual(self.b.submit(OR("x", REL, "SELL", 10), at(300)).status, "ACCEPTED")
        self.assertEqual(self.b.state.orders["x"]["filled"], 0)
        self.b.on_quote(q(REL, 301))
        self.assertEqual(self.b.state.orders["x"]["filled"], 10)

    def test_after_a_restart_there_are_no_marks_and_new_risk_is_rejected(self):
        self.enter("o1")
        again = self.broker()
        self.assertEqual(again.state.positions[REL.id]["qty"], 10)
        self.assertIsNone(again.equity())
        again.on_quote(q(TCS, 5, 1000.0))
        r = again.submit(self.buy("n", TCS), at(5))
        self.assertTrue(any("equity" in x for x in r.reasons), r.reasons)
        again.on_quote(q(REL, 6))
        self.assertIsNotNone(again.equity(at(6)))

    def test_duplicate_order_id_never_fills_twice(self):
        self.enter("o1")
        r = self.b.submit(self.buy("o1"), at(5))
        self.assertEqual(r.status, "DUPLICATE")
        self.b.on_quote(q(REL, 6))
        self.assertEqual(self.b.state.positions[REL.id]["qty"], 10)
        self.assertEqual(self.broker().submit(self.buy("o1"), at(7)).status, "DUPLICATE")     # also after a restart

    def test_a_rejected_order_id_cannot_be_reused(self):
        self.assertEqual(self.b.submit(self.buy("o9"), at(0)).status, "REJECTED")
        self.b.on_quote(q(REL, 1))
        self.assertEqual(self.b.submit(self.buy("o9"), at(1)).status, "DUPLICATE")

    def test_duplicate_and_out_of_order_quotes_do_nothing(self):
        self.b.on_quote(q(REL, 5))
        self.b.submit(self.buy(), at(5))
        self.assertEqual(self.b.on_quote(q(REL, 5)), [])
        self.assertEqual(self.b.on_quote(q(REL, 3, 500.0)), [])
        self.assertEqual(self.b.quotes[REL.id].last, 1000.0)
        self.assertEqual(self.b.ignored_quotes["duplicate"], 1)
        self.assertEqual(self.b.ignored_quotes["out_of_order"], 1)
        self.assertEqual(self.b.state.orders["o1"]["filled"], 0)

    def test_malformed_quotes_are_recorded_and_ignored(self):
        self.b.on_quote(q(REL, 0))
        self.b.submit(self.buy(), at(0))
        bad = [Quote(REL.id, at(1), -5.0, 1.0, 2.0, 10, 10), Quote(REL.id, at(1), 100.0, 101.0, 100.0, 10, 10),
               Quote(REL.id, at(1), 100.0, 99.0, None, 10, 10), Quote(REL.id, dt.datetime(2026, 11, 2, 10, 0), 100.0, 99.0, 101.0)]
        for x in bad:
            self.assertEqual(self.b.on_quote(x, now=at(1)), [])
        self.assertEqual(self.b.ignored_quotes["invalid"], 4)
        self.assertEqual(len(list(self.b.ledger.events("data_quality"))), 4)
        self.assertEqual(self.b.state.orders["o1"]["filled"], 0)

    def test_a_quote_from_the_future_is_refused(self):
        self.assertEqual(self.b.on_quote(q(REL, 100), now=at(0)), [])
        self.assertEqual(self.b.ignored_quotes["future"], 1)
        self.assertNotIn(REL.id, self.b.quotes)

    def test_rejection_after_acceptance_keeps_the_partial_fill(self):
        self.b.on_quote(q(REL, 0, size=10 ** 6))
        self.b.submit(self.buy(qty=100), at(0))
        self.b.on_quote(q(REL, 1, size=300))
        self.assertEqual(self.b.state.positions[REL.id]["qty"], 30)
        self.assertTrue(self.b.exchange_reject("o1", "RMS: price band", at(2)))
        self.b.on_quote(q(REL, 3, size=10 ** 6))
        self.assertEqual(self.b.state.positions[REL.id]["qty"], 30)
        self.assertEqual(self.b.state.orders["o1"]["status"], "REJECTED")
        self.assertFalse(self.b.exchange_reject("o1", "again", at(4)))

    def test_invalid_contracts_are_rejected(self):
        bad = [Instrument("X", "cash", lot=5, sector="S"),
               Instrument("X", "futures", sector="S"),
               Instrument("X", "futures", lot=0, expiry=dt.date(2026, 11, 24), sector="S"),
               Instrument("X", "options", lot=50, expiry=dt.date(2026, 11, 24), strike=-1.0, option_type="CE", sector="S"),
               Instrument("X", "options", lot=50, expiry=dt.date(2026, 11, 24), strike=100.0, option_type="XX", sector="S"),
               Instrument("X", "futures", lot=50, expiry=dt.date(2026, 10, 27), sector="S"),
               Instrument("", "cash", sector="S"),
               Instrument("X", "bonds", sector="S")]
        for k, inst in enumerate(bad):
            with self.assertRaises(InvalidContract):
                inst.validate(DAY)
        r = self.b.submit(OR("e", bad[5], "BUY", 50, product="NRML", stop_loss=1.0), at(0))
        self.assertEqual(r.status, "REJECTED")
        self.assertTrue(any("expired" in x for x in r.reasons))

    def test_a_failed_ledger_write_halts_the_broker_and_changes_nothing(self):
        self.enter("o1")
        before = (self.b.state.cash, self.b.state.positions[REL.id]["qty"], self.b.ledger.seq)
        real = self.b.ledger.db
        self.b.on_quote(q(TCS, 2, 1000.0))
        before = (self.b.state.cash, self.b.state.positions[REL.id]["qty"], self.b.ledger.seq)

        class Broken:
            in_transaction = False

            def execute(self, *a, **k):
                raise sqlite3.OperationalError("disk I/O error")

        self.b.ledger.db = Broken()
        r = self.b.submit(self.buy("n", TCS), at(3))
        self.assertEqual(r.status, "REJECTED")
        self.assertTrue(any("ledger" in x for x in r.reasons), r.reasons)
        self.assertIsNotNone(self.b.halted)
        self.assertEqual((self.b.state.cash, self.b.state.positions[REL.id]["qty"], self.b.ledger.seq), before)
        self.assertNotIn("n", self.b.state.orders)
        # halted: even with the database back, no quote fills and no order is taken until a restart
        self.b.ledger.db = real
        self.assertEqual(self.b.submit(OR("x", REL, "SELL", 10), at(4)).status, "REJECTED")
        self.assertEqual(self.b.on_quote(q(REL, 5)), [])
        again = self.broker()
        self.assertIsNone(again.halted)
        self.assertEqual(again.state.positions[REL.id]["qty"], 10)
        self.assertEqual(again.ledger.verify(), [])

    def test_a_write_failing_midway_rolls_back(self):
        led = Ledger(os.path.join(self.tmp, "w.sqlite"))
        led.append(at(0).isoformat(), "x", {"n": 1})
        led.db.execute("CREATE TRIGGER boom BEFORE INSERT ON events BEGIN SELECT RAISE(ABORT, 'boom'); END")
        seq, last = led.seq, led.last
        with self.assertRaises(sqlite3.Error):
            led.append(at(1).isoformat(), "x", {"n": 2})
        self.assertEqual((led.seq, led.last), (seq, last))
        self.assertFalse(led.db.in_transaction)
        led.db.execute("DROP TRIGGER boom")
        led.append(at(2).isoformat(), "x", {"n": 3})
        self.assertEqual(led.verify(), [])
        led.close()

    def test_a_crash_between_events_replays_consistently(self):
        self.enter("o1")
        self.b.on_quote(q(REL, 2))
        self.b.submit(OR("x", REL, "SELL", 4), at(2))
        # the process dies here: a new one opens the same file
        again = self.broker()
        self.assertEqual(again.state.orders["x"]["status"], "OPEN")
        self.assertAlmostEqual(again.state.cash, self.b.state.cash)
        again.on_quote(q(REL, 3))
        self.assertEqual(again.state.positions[REL.id]["qty"], 6)


class LedgerIntegrity(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "l.sqlite")
        self.led = Ledger(self.path)
        for k in range(3):
            self.led.append(at(k).isoformat(), "x", {"n": k})

    def tearDown(self):
        self.led.close()
        shutil.rmtree(self.tmp)

    def _no_triggers(self):
        self.led.db.execute("DROP TRIGGER events_no_update")
        self.led.db.execute("DROP TRIGGER events_no_delete")

    def test_update_and_delete_are_refused(self):
        with self.assertRaises(sqlite3.Error):
            self.led.db.execute("UPDATE events SET payload='{}' WHERE seq=1")
        with self.assertRaises(sqlite3.Error):
            self.led.db.execute("DELETE FROM events WHERE seq=1")
        self.assertEqual(self.led.verify(), [])

    def test_an_edit_around_the_triggers_is_detected_at_open(self):
        self._no_triggers()
        self.led.db.execute("UPDATE events SET payload='{\"n\": 99}' WHERE seq=2")
        self.assertTrue(self.led.verify())
        with self.assertRaises(LedgerDamaged):
            Ledger(self.path)

    def test_a_deleted_event_is_detected(self):
        self._no_triggers()
        self.led.db.execute("DELETE FROM events WHERE seq=2")
        self.assertTrue(self.led.verify())
        with self.assertRaises(LedgerDamaged):
            PaperBroker(self.path)

    def test_migrations_run_once_and_reopening_keeps_events(self):
        self.assertEqual(self.led.schema_version(), 1)
        b = Ledger(self.path)
        self.assertEqual(b.seq, 3)
        self.assertEqual(b.schema_version(), 1)
        b.close()

    def test_backup_is_a_verifiable_copy(self):
        t = os.path.join(self.tmp, "b", "copy.sqlite")
        self.led.backup(t)
        c = Ledger(t)
        self.assertEqual((c.seq, c.verify()), (3, []))
        c.close()


class Safety(unittest.TestCase):
    def test_live_trading_is_off(self):
        self.assertIs(safety.LIVE_TRADING_ENABLED, False)
        with self.assertRaises(safety.LiveTradingDisabled):
            safety.assert_paper(False)

    def test_the_broker_refuses_to_start_if_the_lock_is_ever_turned_on(self):
        safety.LIVE_TRADING_ENABLED = True
        try:
            with self.assertRaises(safety.LiveTradingDisabled):
                PaperBroker(":memory:")
        finally:
            safety.LIVE_TRADING_ENABLED = False

    def test_paper_and_risk_have_no_way_to_reach_a_network(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        banned = {"socket", "http", "urllib", "requests", "kiteconnect", "websocket", "websockets", "aiohttp", "ssl", "ftplib"}
        files = glob.glob(os.path.join(root, "india_quant", "paper", "*.py")) + \
            glob.glob(os.path.join(root, "india_quant", "risk", "*.py"))
        self.assertGreaterEqual(len(files), 6)
        for f in files:
            with open(f, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module or ""]
                for n in names:
                    self.assertNotIn(n.split(".")[0], banned, f)


class Greeks(unittest.TestCase):
    def test_implied_vol_round_trip_and_put_call_parity(self):
        f, k, t = 26000.0, 26500.0, 20 / 365.0
        c = G.price("CE", f, k, t, 0.15)
        p = G.price("PE", f, k, t, 0.15)
        self.assertAlmostEqual(c - p, f - k, places=6)
        self.assertAlmostEqual(G.implied_vol("CE", f, k, t, c), 0.15, places=5)
        self.assertIsNone(G.implied_vol("CE", f, k, t, 0.0))
        self.assertIsNone(G.implied_vol("CE", f, k, t, 10 ** 6))

    def test_greeks_against_a_numerical_difference(self):
        f, k, t, v = 26000.0, 26000.0, 20 / 365.0, 0.15
        g = G.greeks("CE", f, k, t, v)
        self.assertAlmostEqual(g["delta"], (G.price("CE", f + 1, k, t, v) - G.price("CE", f - 1, k, t, v)) / 2, places=3)
        self.assertAlmostEqual(g["vega"], (G.price("CE", f, k, t, v + 0.005) - G.price("CE", f, k, t, v - 0.005)), places=2)
        self.assertLess(G.greeks("PE", f, k, t, v)["delta"], 0)


class MatchingUnits(unittest.TestCase):
    def test_a_stop_buy_triggers_upward(self):
        cfg = dict(latency_ms=0, participation_pct=10.0, resting_limit_participation_pct=2.0,
                   slippage_bps={"cash": 3.0}, modelled_half_spread_bps={"cash": 5.0}, tick={})
        o = {"instrument": REL, "side": "BUY", "qty": 10, "filled": 0, "order_type": "STOP", "trigger": 1010.0,
             "price": None, "active_from": at(0), "rested": False, "triggered": False}
        self.assertEqual(M.match(o, q(REL, 1, 1005.0), cfg, at(1))["qty"], 0)
        r = M.match(o, q(REL, 2, 1012.0), cfg, at(2))
        self.assertEqual((r["qty"], r["triggered"]), (10, True))
        self.assertGreater(r["price"], 1012.0)


if __name__ == "__main__":
    unittest.main()
