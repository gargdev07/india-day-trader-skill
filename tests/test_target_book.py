import datetime as dt
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from india_quant import calendar as cal
from india_quant.live.target_book import OPEN, TARGET, TargetBook, book_limits
from india_quant.paper.broker import PaperBroker
from india_quant.paper.models import Quote
from india_quant.strategy import registry

JULY = dt.date(2025, 7, 1)
AUGUST = dt.date(2025, 8, 1)
SLOT = JULY + dt.timedelta(days=1)


class Strategy:
    HOLD_WHILE_SELECTED = True
    definition = registry.get("mom2_plain").definition

    def rebalance_dates(self, calendar):
        return [JULY, AUGUST]

    def prepare(self, bars, ctx):
        return None

    def select(self, day, snapshot, ctx):
        names = ctx.get("selected", [])
        return [SimpleNamespace(instrument=s, features={"weight": 1 / len(names)}) for s in names
                if s in snapshot]


def dataset(day, names):
    return SimpleNamespace(calendar=[JULY, AUGUST], context={"selected": names},
                           bars={s: [{"d": day, "u": True}] for s in names})


def broker(path=":memory:"):
    return PaperBroker(path, limits=book_limits(), strategy_status=lambda sid: "PAPER_APPROVED")


def quotes(day, size=10000):
    now = cal.session(day).open + dt.timedelta(seconds=1)
    return now, Quote("AAA", now, 100, bid=99.95, ask=100.05, bid_size=size, ask_size=size)


def test_freezes_ranked_targets_and_never_trades_before_next_session():
    b = broker()
    try:
        book = TargetBook(b, Strategy())
        b.set_capital(100000, cal.session(JULY).open)
        names = ["A%02d" % i for i in range(15)]
        ds = dataset(JULY, names)
        with pytest.raises(ValueError, match="completed session"):
            book.decide(ds, JULY, cal.session(JULY).open)
        book.decide(ds, JULY, cal.session(JULY).close)
        assert len(book.target["ranking"]) == 15
        assert [x["symbol"] for x in book.target["targets"]] == names[:10]
        assert sum(x["weight"] for x in book.target["targets"]) == pytest.approx(1)
        book.decide(dataset(JULY, ["ZZZ"]), JULY, cal.session(JULY).close)
        assert len(list(b.ledger.events(TARGET))) == 1
        now, quote = quotes(JULY)
        book.submit_open({"AAA": quote}, now, {"AAA"}, {})
        assert not b.state.orders
    finally:
        b.ledger.close()


def test_partial_fill_survives_restart_and_rebalance_does_not_add_a_fake_stop(tmp_path: Path):
    path = tmp_path / "portfolio.sqlite"
    b = broker(path)
    try:
        book = TargetBook(b, Strategy())
        b.set_capital(100000, cal.session(JULY).open)
        book.decide(dataset(JULY, ["AAA"]), JULY, cal.session(JULY).close)
        now, quote = quotes(SLOT)
        book.submit_open({"AAA": quote}, now, {"AAA"}, {"AAA": "industry"})
        buy, = b.state.orders.values()
        assert buy["stop_loss"] is None
        assert buy["qty"] < 70
        assert not b.state.open_positions()
        later = now + dt.timedelta(seconds=1)
        b.on_quote(Quote("AAA", later, 100, bid=99.95, ask=100.05, bid_size=20, ask_size=20))
        assert b.state.open_positions()["AAA"]["qty"] == 2
        b.close_day(cal.session(SLOT).close)
    finally:
        b.ledger.close()

    b = broker(path)
    try:
        book = TargetBook(b, Strategy())
        book.submit_open({"AAA": quote}, now, {"AAA"}, {"AAA": "industry"})
        assert len(list(b.ledger.events(OPEN))) == 1
        book.decide(dataset(AUGUST, []), AUGUST, cal.session(AUGUST).close)
        exit_day = dt.date(2025, 8, 4)
        now, quote = quotes(exit_day)
        book.submit_open({}, now, set(), {})
        assert b.state.open_positions()["AAA"]["qty"] == 2
        b.close_day(cal.session(exit_day).close)
        next_day = exit_day + dt.timedelta(days=1)
        now, quote = quotes(next_day)
        book.submit_open({"AAA": quote}, now, set(), {})
        sell = list(b.state.orders.values())[-1]
        assert sell["side"] == "SELL" and sell["qty"] == 2
        later = now + dt.timedelta(seconds=1)
        b.on_quote(Quote("AAA", later, 100, bid=99.95, ask=100.05, bid_size=100, ask_size=100))
        assert not b.state.open_positions()
        assert not b.ledger.verify()
    finally:
        b.ledger.close()


def test_entry_news_can_block_without_creating_an_order():
    b = broker()
    try:
        book = TargetBook(b, Strategy(), entry_gate=lambda *_: (False, ["news stale"], {}))
        b.set_capital(100000, cal.session(JULY).open)
        book.decide(dataset(JULY, ["AAA"]), JULY, cal.session(JULY).close)
        now, quote = quotes(SLOT)
        book.submit_open({"AAA": quote}, now, {"AAA"}, {"AAA": "industry"})
        assert not b.state.orders
        event, = b.ledger.events("engine_portfolio_news")
        assert event["payload"]["reasons"] == ["news stale"]
    finally:
        b.ledger.close()


def test_public_event_exit_overrides_a_still_selected_target():
    b = broker()
    try:
        book = TargetBook(b, Strategy())
        b.set_capital(100000, cal.session(JULY).open)
        book.decide(dataset(JULY, ["AAA"]), JULY, cal.session(JULY).close)
        now, quote = quotes(SLOT)
        book.submit_open({"AAA": quote}, now, {"AAA"}, {})
        later = now + dt.timedelta(seconds=1)
        b.on_quote(Quote("AAA", later, 100, bid=99.95, ask=100.05, bid_size=10000, ask_size=10000))
        assert "AAA" in b.state.open_positions()
        b.close_day(cal.session(SLOT).close)
        now, quote = quotes(dt.date(2025, 7, 3))
        book.submit_open({"AAA": quote}, now, {"AAA"}, {}, forced_exits={"AAA"})
        assert list(b.state.orders.values())[-1]["side"] == "SELL"
        later = now + dt.timedelta(seconds=1)
        b.on_quote(Quote("AAA", later, 100, bid=99.95, ask=100.05, bid_size=10000, ask_size=10000))
        assert not b.state.open_positions()
        b.close_day(cal.session(dt.date(2025, 7, 3)).close)
        now, quote = quotes(dt.date(2025, 7, 4))
        book.submit_open({"AAA": quote}, now, {"AAA"}, {}, forced_exits={"AAA"})
        assert not any(o["status"] == "ACCEPTED" and o["side"] == "BUY" for o in b.state.orders.values())
    finally:
        b.ledger.close()


def test_paused_book_does_not_submit_repeated_rejected_entries():
    b = broker()
    try:
        book = TargetBook(b, Strategy())
        b.set_capital(100000, cal.session(JULY).open)
        book.decide(dataset(JULY, ["AAA"]), JULY, cal.session(JULY).close)
        now, quote = quotes(SLOT)
        b.kill("test pause", now)
        book.submit_open({"AAA": quote}, now, {"AAA"}, {})
        assert not b.state.orders and not b.state.rejected
        assert any(e["payload"]["reason"] == "new entries paused by broker risk control"
                   for e in b.ledger.events("engine_portfolio_skip"))
    finally:
        b.ledger.close()


def test_daily_loss_baseline_does_not_charge_yesterdays_gap_twice():
    b = broker()
    try:
        book = TargetBook(b, Strategy())
        b.set_capital(100000, cal.session(JULY).open)
        book.decide(dataset(JULY, ["AAA"]), JULY, cal.session(JULY).close)
        now, quote = quotes(SLOT)
        book.submit_open({"AAA": quote}, now, {"AAA"}, {"AAA": "industry"})
        b.on_quote(Quote("AAA", now + dt.timedelta(seconds=1), 100, volume=10000))
        assert b.state.open_positions()
        close = cal.session(SLOT).close
        b.on_quote(Quote("AAA", close, 90), match=False)
        b.close_day(close)
        next_session = SLOT + dt.timedelta(days=1)
        later = cal.session(next_session).open
        b.on_quote(Quote("AAA", later, 90), match=False)
        assert b._loss_since(next_session, later) == pytest.approx(0)
        assert b._loss_since(SLOT, later) > 0
    finally:
        b.ledger.close()


@pytest.mark.parametrize('coverage', ['complete','late_only','ltp_only','committed_close'])
def test_observed_quotes_reuse_targets_and_respect_time_order(tmp_path, monkeypatch, coverage):
    from india_quant.intraday.ticks import ACCEPTED
    from india_quant.live import target_shadow as shadow
    from india_quant.live import readiness
    # Synthetic fixture dates use the older secondary calendar; emulate verified hours here.
    monkeypatch.setattr(cal, "primary_session", lambda day: cal.session(day) is not None)

    ledger_path = tmp_path / 'shadow.sqlite'
    b = broker(ledger_path)
    try:
        book = TargetBook(b, Strategy())
        b.set_capital(100000, cal.session(JULY).open)
        b.record(cal.session(JULY).open, shadow.SETUP, strategy=book.key)
        ds = dataset(JULY, ["AAA"])
        ds.context["industry"] = {"AAA": "industry"}
        book.decide(ds, JULY, cal.session(JULY).close)
        monkeypatch.setattr(shadow, "cash_rows", lambda *_: {"AAA": {"close": 100, "series": "EQ", "isin": "A"}})
        monkeypatch.setattr(shadow, "action_days", lambda *_: {})
        opening = cal.session(SLOT).open
        rows = []
        observations = [(58, 100.05), (61, 99.95), (63, 99.95)]
        if coverage == 'late_only':
            observations = [(58,100.05),(121,99.95)]
        elif coverage == 'ltp_only':
            observations.append((121,99.95))
        for seconds, ask in observations:
            ts = (opening + dt.timedelta(seconds=seconds)).isoformat()
            rows.append({"instrument": "AAA", "segment": "nse_cm", "kind": "quote", "status": ACCEPTED,
                         "fresh": True, "recv": ts, "exchange_time": ts, "ltp": 100, "bid": 99.9,
                         "ask": ask, "bid_qty": 10000, "ask_qty": 10000})
            if coverage == 'ltp_only' and 60 <= seconds < 120:
                for field in ('ask','bid','ask_qty','bid_qty'):
                    rows[-1].pop(field)
                rows[-1]['volume'] = 1000000
        path = tmp_path / "normalized.jsonl"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf8")
        raw_root = None
        if coverage == 'committed_close':
            import pyarrow as pa
            import pyarrow.parquet as pq
            from india_quant.intraday import quote_provenance
            # Raw parser is tested separately on real binary fixture frames.
            monkeypatch.setattr(quote_provenance, 'verify_opening_quotes', lambda *args: 3)
            raw_root=tmp_path/'raw';folder=raw_root/str(SLOT);folder.mkdir(parents=True)
            path=path.rename(tmp_path/'frames-001.jsonl')
            (folder/path.name).write_text('raw fixture');(folder/path.name).with_suffix('.meta.json').write_text('{}')
            folder=tmp_path/'validated'/'cm';folder.mkdir(parents=True)
            row={'symbol':'AAA','series':'EQ','isin':'A','open':100.,'close':100.,'volume':1000,'valid':True}
            for day in (JULY,SLOT):
                pq.write_table(pa.Table.from_pylist([row]),folder/(str(day)+'.parquet'))
        result = shadow.observe(book, tmp_path, SLOT, [path], raw_root=raw_root)
        order, = b.ledger.events("order_accepted")
        if coverage in ('complete','committed_close'):
            assert result["open_positions"]["AAA"] > 0
            fill, = b.ledger.events("fill")
            assert order["at"] < fill["at"]
            assert not result['missing_execution_quotes']
        else:
            assert not result['open_positions'] and not list(b.ledger.events('fill'))
            assert result['missing_execution_quotes'] == [order['payload']['client_order_id']]
        assert not b.ledger.verify()
        evidence = readiness.shadow_evidence(ledger_path, book.strategy,
                                             reference_root=tmp_path if raw_root else None)
        complete=coverage in ('complete','committed_close')
        assert evidence['observed_sessions'] == ([str(SLOT)] if complete else [])
        assert evidence['incomplete_execution_sessions'] == ([] if complete else [str(SLOT)])
        if raw_root:
            assert not evidence['valuation_integrity_issues']
            (tmp_path/'validated'/'cm'/(str(SLOT)+'.parquet')).write_bytes(b'changed')
            evidence=readiness.shadow_evidence(ledger_path,book.strategy,reference_root=tmp_path)
            assert evidence['observed_sessions']==[] and 'digest mismatch' in evidence['valuation_integrity_issues'][str(SLOT)]
        with pytest.raises(ValueError, match="already closed"):
            shadow.observe(book, tmp_path, SLOT, [path])
    finally:
        b.ledger.close()


def test_verified_bonus_preserves_basis_and_blocks_unlisted_shares(tmp_path):
    from india_quant.paper.models import Instrument, OrderRequest

    path = tmp_path / "bonus.sqlite"
    b = broker(path)
    try:
        book = TargetBook(b, Strategy())
        b.set_capital(100000, cal.session(JULY).open)
        book.decide(dataset(JULY, ["AAA"]), JULY, cal.session(JULY).close)
        now, quote = quotes(SLOT)
        book.submit_open({"AAA": quote}, now, {"AAA"}, {"AAA": "industry"})
        later = now + dt.timedelta(seconds=1)
        b.on_quote(Quote("AAA", later, 100, bid=99.95, ask=100.05, bid_size=10000, ask_size=10000))
        b.close_day(cal.session(SLOT).close)
        pos = b.state.open_positions()["AAA"]
        qty, basis, cash = pos["qty"], pos["qty"] * pos["avg"], b.state.cash
        ex = dt.date(2025, 8, 26)
        action = {"kind": "bonus", "ex_date": str(ex), "tradable_from": "2025-08-29"}
        when = cal.session(ex).open
        b.record_cash_share_adjustment("AAA", qty, action, when)
        b.record_cash_share_adjustment("AAA", qty, action, when)
        assert len(list(b.ledger.events("cash_share_adjustment"))) == 1
        assert pos["qty"] == 2 * qty
        assert pos["qty"] * pos["avg"] == pytest.approx(basis)
        assert b.state.cash == cash
        result = b.submit(OrderRequest("all", Instrument("AAA", "cash"), "SELL", 2 * qty,
                                       product="CNC"), when)
        assert result.status == "REJECTED"
        assert "bonus shares are not yet available" in result.reasons[0]
        flat, = b.flatten(when)
        assert b.state.orders[flat]["qty"] == qty
    finally:
        b.ledger.close()
    b = broker(path)
    try:
        assert b.sellable_cash("AAA", ex) == qty
        assert b.sellable_cash("AAA", dt.date(2025, 8, 29)) == 2 * qty
        assert not b.ledger.verify()
    finally:
        b.ledger.close()


def test_sector_cutoff_excludes_future_snapshot_revision(tmp_path):
    from india_quant.data.store import RawStore
    from india_quant.research.target_reference import SectorHistory

    store = RawStore(tmp_path)
    key = "ind_nifty500list_2025-07-01.csv"
    earlier = cal.session(JULY).close
    later = earlier + dt.timedelta(days=1)
    first = store.put("nse", "reference", key, b"Symbol,Industry\nAAA,Textiles\n", "source", retrieved_at=earlier)
    second = store.put("nse", "reference", key, b"Symbol,Industry\nAAA,Banking\n", "source", retrieved_at=later)
    history = SectorHistory(tmp_path)
    assert history.as_of(earlier - dt.timedelta(seconds=1)) == ({}, None)
    labels, metadata = history.as_of(earlier)
    assert labels == {"AAA": "Textiles"} and metadata["sha256"] == first["sha256"]
    labels, metadata = history.as_of(later)
    assert labels == {"AAA": "Banking"} and metadata["sha256"] == second["sha256"]

def test_split_identity_requires_exact_old_and_new_isin():
    from india_quant.research.target_reference import mapped_identity, share_actions

    day = dt.date(2025, 9, 19)
    actions = share_actions()
    assert mapped_identity(day, "TFCILTD", "INE305A01015", "INE305A01023", actions)
    assert not mapped_identity(day, "TFCILTD", "wrong", "INE305A01023", actions)
    assert not mapped_identity(day + dt.timedelta(days=1), "TFCILTD", "INE305A01015", "INE305A01023", actions)
