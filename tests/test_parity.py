"""Fix plan B20: backtest-to-live parity (india_quant.ops.parity) on a synthetic book home. Read only."""

import datetime as dt
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from india_quant.ops import parity as P

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
DAY = dt.date(2026, 11, 18)


def at(h, m, s=0):
    return dt.datetime.combine(DAY, dt.time(h, m, s), IST)


def book(home, symbols=("AAA",), breakout=True, fill_price=None, refuse=None, live_signal=True):
    home = Path(home)
    (home / "candles").mkdir(parents=True)
    lines = []
    for sym in symbols + ("NIFTY 50",):
        for k in range(30):
            o = 100.0
            if breakout and k == 4:
                o, h, l, c = 100.2, 101.8, 100.1, 101.6
            elif breakout and k > 4:
                o, h, l, c = 101.6, 102.0, 101.4, 101.8
            else:
                h, l, c = 101.0, 99.0, 100.2
            lines.append({"instrument": sym, "timeframe": "5m", "start": (at(9, 15) + dt.timedelta(minutes=5 * k)).isoformat(),
                          "open": o, "high": h, "low": l, "close": c, "volume": None if sym == "NIFTY 50" else 1000})
    (home / "candles" / ("%s.jsonl" % DAY)).write_text("\n".join(json.dumps(x) for x in lines), encoding="utf-8")
    con = sqlite3.connect(str(home / "ledger.sqlite"))
    con.execute("create table events (seq integer primary key, at text, kind text, payload text)")
    ev = []
    if live_signal:
        sid = "SIG-1"
        ev.append((at(9, 40, 1).isoformat(), "engine_signal", {"role": "entry", "strategy": "intraday_orb", "instrument_id": "AAA",
                   "event_id": "C|5m|AAA|%s" % at(9, 35).isoformat(), "price": 101.6, "stop_loss": 99.0, "signal_id": sid}))
        ev.append((at(9, 40, 1).isoformat(), "engine_order_created", {"order_id": "ORD-" + sid, "strategy": "intraday_orb"}))
        if refuse:
            ev.append((at(9, 40, 1).isoformat(), "order_rejected", {"client_order_id": "ORD-" + sid, "reasons": [refuse]}))
        if fill_price:
            ev.append((at(9, 40, 3).isoformat(), "fill", {"client_order_id": "ORD-" + sid, "price": fill_price, "qty": 10}))
    for a, k, p in ev:
        con.execute("insert into events (at, kind, payload) values (?, ?, ?)", (a, k, json.dumps(p)))
    con.commit()
    con.close()
    return home


class Parity(unittest.TestCase):
    def run_book(self, **kw):
        home = book(tempfile.mkdtemp(), **kw)
        bars = P.day_bars(home, DAY)
        return P.compare(P.simulate(["intraday_orb"], bars), P.ledger(home, DAY), bars), bars

    def test_the_same_signal_on_the_same_candle_with_slippage_and_latency(self):
        rows, bars = self.run_book(fill_price=101.68)
        self.assertNotIn("NIFTY 50", bars)                                   # an index is never replayed
        r = [x for x in rows if x["symbol"] == "AAA"][0]
        self.assertEqual(r["status"], "both")
        self.assertEqual(r["live_signal"], at(9, 35).isoformat())
        self.assertAlmostEqual(r["live_slippage_bps"], (101.68 / 101.6 - 1) * 10000, places=1)   # the next bar opens 101.6
        self.assertEqual(r["latency_fill_s"], 3.0)
        self.assertEqual(r["model_slippage_bps"], 3.0)

    def test_a_refused_live_order_is_reported_with_its_reason(self):
        rows, _ = self.run_book(refuse="missing input: sector_after")
        self.assertEqual(rows[0]["live_refused"], ["missing input: sector_after"])

    def test_signals_in_one_and_not_the_other(self):
        rows, _ = self.run_book(live_signal=False)
        self.assertEqual(rows[0]["status"], "simulated only")
        rows, _ = self.run_book(breakout=False)
        self.assertEqual(rows[0]["status"], "live only")

    def test_rolling_flags_slippage_above_the_model(self):
        ops = Path(tempfile.mkdtemp())
        for i, px in enumerate((101.6, 101.9)):                              # 0 bps, then about 30 bps
            d = {"session": "2026-11-1%d" % (7 + i), "books": {"shadow": {"rows": [
                {"strategy": "intraday_orb", "symbol": "AAA", "status": "both", "sim_signal": "x", "live_signal": "x",
                 "live_entry": px, "live_slippage_bps": round((px / 101.6 - 1) * 10000, 2)}]}}}
            P.save(ops, d)
        r = P.rolling(ops, dt.date(2026, 11, 18))["by_strategy"]["shadow/intraday_orb"]
        self.assertEqual((r["sessions"], r["matched"], r["live_fills"]), (2, 2, 2))
        self.assertTrue(r["slippage_flag"])


if __name__ == "__main__":
    unittest.main()
