"""Paper execution chronology, ledger recovery, and forward tracking without broker access."""

import datetime as dt
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from india_quant import calendar as cal  # noqa: E402
from india_quant import config  # noqa: E402
from india_quant.live.bridge import Bridge, _upto  # noqa: E402
from india_quant.paper.broker import PaperBroker  # noqa: E402
from india_quant.research import synthetic as Y  # noqa: E402
from india_quant.strategy import registry  # noqa: E402

START, END = dt.date(2025, 6, 2), dt.date(2025, 9, 30)


def run_bridge(status="PAPER_APPROVED", seed=9300):
    ds, _ = Y.market_dataset(Y.Market(seed=seed, stocks=20, edge_pct=0.0, event_prob=0.02))
    ds.context["industry"] = {s: "SECTOR%d" % (i % 6) for i, s in enumerate(ds.bars)}
    tmp = tempfile.mkdtemp()
    b = PaperBroker(os.path.join(tmp, "p.sqlite"), strategy_status=lambda s: status)
    b.set_capital(100000.0, dt.datetime(2025, 5, 30, 9, 0, tzinfo=cal.ist()))
    br = Bridge(b, os.path.join(tmp, "plans.json"), [Y.SynEventStrategy()], lambda s: status)
    for d in [d for d in ds.calendar if START <= d <= END]:
        br.session(ds, d)
    return ds, b, br, tmp


def round_trips(b):
    rt = {}
    for coid, o in b.state.orders.items():
        if o["status"] == "FILLED":
            rt.setdefault(o["instrument"].id, []).append((coid[:10], o["side"]))
    out = []
    for sym, lst in rt.items():
        lst.sort()
        for k, (d, side) in enumerate(lst):
            if side == "BUY":
                nxt = next((x for x in lst[k + 1:] if x[1] == "SELL"), None)
                if nxt:
                    out.append((sym, d, nxt[0]))
    return out


class BridgeMatchesEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ds, cls.b, cls.br, cls.tmp = run_bridge()

    def test_round_trips_have_session_ordering_and_no_closing_price_fills(self):
        trips = round_trips(self.b)
        self.assertGreater(len(trips), 10)
        self.assertTrue(all(entry <= exit_ for _, entry, exit_ in trips))
        open_exits = 0
        for fill in self.b.ledger.events("fill"):
            timestamp = cal.to_ist(dt.datetime.fromisoformat(fill["at"]))
            session = cal.session(timestamp.date())
            self.assertLess(timestamp, session.close)
            order = fill["payload"]["client_order_id"]
            if order.endswith(("-XO", "-B")):
                self.assertGreater(timestamp, session.open)
                self.assertLessEqual(timestamp, session.open + dt.timedelta(seconds=2))
                open_exits += order.endswith("-XO")
        self.assertGreater(open_exits, 0)

    def test_no_rejections_and_ledger_verifies(self):
        # the synthetic calendar trades on NSE holidays, where the risk engine rightly refuses; nothing else is refused
        other = [r for e in self.br.plans["log"] if e["what"] == "rejected" for r in e["reasons"] if not r.startswith("NSE is closed")]
        self.assertFalse(other)
        self.assertEqual(self.b.ledger.verify(), [])

    def test_restart_resumes_identically(self):
        again = PaperBroker(os.path.join(self.tmp, "p.sqlite"), strategy_status=lambda s: "PAPER_APPROVED")
        self.assertAlmostEqual(again.state.cash, self.b.state.cash, places=6)
        plans = json.load(open(os.path.join(self.tmp, "plans.json"), encoding="utf-8"))
        self.assertEqual(plans["last_session"], str(max(d for d in self.ds.calendar if d <= END)))
        again.ledger.close()


class Approval(unittest.TestCase):
    def test_unapproved_strategy_places_nothing(self):
        _, b, _, _ = run_bridge(status="REJECTED")
        self.assertFalse(b.state.orders)

    def test_decisions_never_see_later_bars(self):
        bars = [{"d": dt.date(2025, 1, k)} for k in range(1, 10)]
        self.assertEqual(_upto(bars, dt.date(2025, 1, 4))[-1]["d"], dt.date(2025, 1, 4))
        self.assertEqual(len(_upto(bars, dt.date(2024, 12, 31))), 0)


class ForwardConfig(unittest.TestCase):
    def test_tracked_strategies_exist_and_none_is_promoted(self):
        cfg = config.load("live/forward.json")
        for sid in cfg["track"]:
            registry.get(*sid.split("@", 1))                       # an id, or id@version
        self.assertEqual(cfg["paper"]["strategies_from_status"], ["PAPER_APPROVED", "PAPER_ACTIVE"])

    def test_live_module_imports_no_network_or_broker_api(self):
        import ast
        folder = os.path.join(ROOT, "india_quant", "live")
        for name in os.listdir(folder):
            if name.endswith(".py"):
                tree = ast.parse(open(os.path.join(folder, name), encoding="utf-8").read())
                mods = {n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)} | \
                       {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
                self.assertFalse({m for m in mods if any(x in m for x in ("kite", "requests", "urllib", "socket", "http"))}, name)


if __name__ == "__main__":
    unittest.main()
