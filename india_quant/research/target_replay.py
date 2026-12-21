"""Replay monthly targets with the paper broker and raw NSE cash bars."""

import argparse
import datetime as dt
import json
from collections import Counter, defaultdict, deque
from pathlib import Path
from statistics import median

from .. import calendar as cal
from ..live.target_book import SKIP, TARGET, TargetBook, book_limits
from ..paper.broker import PaperBroker, WORKING
from ..paper.models import Quote
from ..strategy import registry
from . import data, portfolio, runner
from .portfolio_cycle_broker import PortfolioCycleBroker
from .target_reference import (SectorHistory, action_days, announced_events, event_notices,
                               mapped_identity, reconcile_share_actions, share_actions)

SERIES = ("EQ", "BE", "BZ")
OPEN_VOLUME_FRACTION = 0.01
MODEL_OPEN = dt.time(9, 15)
MODEL_CLOSE = dt.time(15, 30)


def account_sessions(root, signal_calendar):
    """Mark positions on every validated cash archive date, not only index dates.

    Include index dates without a corresponding archive so missing files are
    reported. The frozen research signal calendar itself stays unchanged.
    """
    dates = set(signal_calendar)
    for path in (Path(root) / 'validated' / 'cm').glob('????-??-??.parquet'):
        try:
            dates.add(dt.date.fromisoformat(path.stem))
        except ValueError:
            continue
    return sorted(dates)


def model_session(day, segment="cash"):
    """Synthetic timestamps for research replay on dates present in validated NSE cash data.

    This is intentionally separate from the live exchange calendar: the archive itself confirms that a cash file
    exists for the date, while the regular-session timestamps only order modelled open/close events. Special-session
    hours and real intraday execution are not inferred from this helper.
    """
    tz = cal.ist()
    return cal.Session(day, dt.datetime.combine(day, MODEL_OPEN, tz),
                       dt.datetime.combine(day, MODEL_CLOSE, tz), "historical model timestamps")


def cash_rows(root, day):
    import pyarrow.parquet as pq

    path = root / "validated" / "cm" / ("%s.parquet" % day)
    if not path.is_file():
        return {}
    table = pq.read_table(path, columns=["symbol", "series", "isin", "open", "close", "volume", "valid"],
                          filters=[("valid", "=", True), ("series", "in", list(SERIES))])
    rows = {}
    for row in table.to_pylist():
        series = row["series"]
        if not row["valid"] or series not in SERIES:
            continue
        symbol = row["symbol"]
        if symbol not in rows or SERIES.index(series) < SERIES.index(rows[symbol]["series"]):
            rows[symbol] = row
    return rows


def _opening_quotes(book, rows, history, now):
    quotes = {}
    for symbol in book.required_symbols() & rows.keys():
        volume = history[symbol]
        row = rows[symbol]
        if row["open"] and len(volume) >= 5:
            baseline = int(median(volume) * OPEN_VOLUME_FRACTION)
            quotes[symbol] = Quote(symbol, now, row["open"], volume=baseline)
    return quotes


def _close(broker, rows, now):
    for order_id, order in list(broker.state.orders.items()):
        if order["status"] in WORKING:
            broker.cancel(order_id, now, "opening order window ended")
    stale = []
    for symbol in broker.state.open_positions():
        price = rows.get(symbol, {}).get("close")
        if price:
            broker.on_quote(Quote(symbol, now, price), now, match=False)
        else:
            stale.append(symbol)
    valuation = broker.equity()
    broker.close_day(now, marks_complete=not stale)
    return valuation, stale


def missing_held_marks(held, rows):
    """A carried price cannot establish the value of an unquoted position."""
    return sorted(symbol for symbol in held if not rows.get(symbol, {}).get("close"))


def replay_limits(diagnostic_sector_cap=None):
    """Return isolated limits for a research replay without changing runtime configuration."""
    limits = book_limits()
    if diagnostic_sector_cap is not None:
        if not 0 < diagnostic_sector_cap <= 100:
            raise ValueError("diagnostic sector cap must be in (0, 100]")
        limits = dict(limits, max_sector_exposure_pct=diagnostic_sector_cap)
    return limits


def diagnostic_position_policy(policy, cap=None):
    """Tighten sizing in a research book without modifying shared risk configuration."""
    if cap is None:
        return dict(policy)
    if not 0 < cap <= policy["max_position_pct"]:
        raise ValueError("diagnostic position cap must be positive and no greater than the configured cap")
    return dict(policy, max_position_pct=cap)


def replay(root, ds, strategy, start, end, capital=100000, diagnostic_sector_cap=None,
           diagnostic_position_cap=None, public_event_guards=False, event_guard_profile=1,
           monthly_portfolio_streak=False, include_exposure_path=False):
    """Use next-session synthetic opening observations and a dedicated in-memory book."""
    root = Path(root)
    archive_calendar = account_sessions(root, ds.calendar)
    sessions = [d for d in archive_calendar if start <= d <= end]
    index_days = set(ds.calendar)
    if not sessions:
        raise ValueError("no dataset sessions in the requested window")
    actions = action_days(root)
    verified_actions = share_actions()
    notices = event_notices(event_guard_profile) if public_event_guards else []
    event_exits = []
    sectors = SectorHistory(root)
    broker_args = dict(limits=replay_limits(diagnostic_sector_cap),
                       strategy_status=lambda sid: "PAPER_APPROVED" if sid == strategy.definition.id else None,
                       session_provider=model_session)
    broker = (PortfolioCycleBroker(strategy.definition.id, **broker_args) if monthly_portfolio_streak
              else PaperBroker(":memory:", **broker_args))
    try:
        book = TargetBook(broker, strategy, session_provider=model_session)
        book.policy = diagnostic_position_policy(book.policy, diagnostic_position_cap)
        broker.set_capital(capital, dt.datetime.combine(start, dt.time(8), cal.ist()))
        history = defaultdict(lambda: deque(maxlen=20))
        for day in [d for d in archive_calendar if d < start][-20:]:
            for symbol, row in cash_rows(root, day).items():
                if row["volume"]:
                    history[symbol].append(row["volume"])
        equity = [(start - dt.timedelta(days=1), capital)]
        exposure_path = []
        missing, stale_marks = [], []
        instrument_ids = {}
        stopped = None
        cycle_month, cycle_open = None, capital
        for day in sessions:
            # This replay's dates come from validated NSE bhavcopies. Do not use the live calendar here: the official
            # live calendar deliberately covers only verified recent years, while historical files are the session
            # source for this synthetic, non-executable replay.
            session = model_session(day)
            month = day.strftime("%Y-%m")
            if monthly_portfolio_streak and cycle_month and month != cycle_month:
                cycle_close = equity[-1][1]
                broker.close_portfolio_cycle(cycle_month, cycle_open, cycle_close, session.open)
                cycle_open = cycle_close
            cycle_month = month
            held = broker.state.open_positions()
            rows = cash_rows(root, day)
            if not rows or not session or session.open is None:
                missing.append(str(day))
                continue
            unpriced = missing_held_marks(held, rows)
            if unpriced:
                stopped = {"date": str(day), "reason": "held position has no valid cash close",
                           "symbols": unpriced}
                break
            changed = [s for s in held if s in rows and s in instrument_ids and rows[s]["isin"] != instrument_ids[s]
                       and not mapped_identity(day, s, instrument_ids[s], rows[s]["isin"], verified_actions)]
            if changed:
                stopped = {"date": str(day), "reason": "held instrument identity changed", "symbols": sorted(changed)}
                break
            now = session.open + dt.timedelta(seconds=1)
            blocked = reconcile_share_actions(broker, day, now, held, actions.get(day, set()), rows, verified_actions)
            if blocked:
                stopped = {"date": str(day), "reason": "held corporate action requires reconciliation",
                           "symbols": blocked}
                break
            quotes = _opening_quotes(book, rows, history, now)
            guarded = announced_events(day, notices)
            for symbol in sorted(held.keys() & guarded.keys()):
                event_exits.append({"date": str(day), "symbol": symbol,
                                    "source": guarded[symbol]["source"]})
            buyable = {s for s in quotes if rows[s]["series"] == "EQ" and s not in actions.get(day, set())}
            book.submit_open(quotes, now, buyable - guarded.keys(),
                             book.target["sectors"] if book.target else {}, forced_exits=guarded)
            later = now + dt.timedelta(milliseconds=max(1, broker.exec["latency_ms"]))
            for symbol, quote in sorted(quotes.items()):
                broker.on_quote(Quote(symbol, later, quote.last, volume=2 * quote.volume), later)
            close = cal.cash_final_close(session) + dt.timedelta(seconds=1)
            nav, stale = _close(broker, rows, close)
            instrument_ids = {s: rows[s]["isin"] if s in rows else instrument_ids.get(s)
                              for s in broker.state.open_positions()}
            if nav is not None:
                equity.append((day, nav))
            if include_exposure_path:
                positions = broker.state.open_positions()
                value = None if stale else sum(p['qty'] * rows[s]['close'] for s, p in positions.items())
                exposure_path.append({'date': str(day), 'nav': nav, 'stock_value': value,
                                      'suspended': strategy.definition.id in broker.state.suspended})
            if stale:
                stale_marks.append({"date": str(day), "symbols": stale})
            if day in index_days:
                labels, source = sectors.as_of(close)
                book.decide(ds, day, close, sectors=labels, sector_source=source)
            for symbol, row in rows.items():
                if row["volume"]:
                    history[symbol].append(row["volume"])

        events = list(broker.ledger.events())
        counts = Counter(e["kind"] for e in events)
        fill_times = [e["at"] for e in events if e["kind"] == "fill"]
        risk_events = [{"at": e["at"], "kind": e["kind"], "details": e["payload"]}
                       for e in events if e["kind"] in ("kill_engaged", "strategy_suspended")]
        assumptions = [e["payload"]["action"] for e in events if e["kind"] == "cash_share_adjustment"
                       and e["payload"]["action"].get("listing_assumption")]
        quoted_through = equity[-1][0] if len(equity) > 1 else None
        benchmark = {}
        if quoted_through:
            prices, _ = portfolio.niftybees(start, quoted_through, root)
            first = next(iter(prices.values()), None)
            if first:
                benchmark_share = book.share * min(1, book.policy["max_positions"] *
                                                    book.policy["max_position_pct"] / 100)
                mix = [(d, capital * (1 - benchmark_share + benchmark_share * price / first))
                       for d, price in prices.items()]
                benchmark = portfolio.metrics(mix, capital)
        return {**({'exposure_path': exposure_path} if include_exposure_path else {}),
                "evidence": "historical_modelled_open", "strategy": book.key,
                "public_event_guards": public_event_guards,
                "event_guard_profile": event_guard_profile if public_event_guards else None,
                "monthly_portfolio_streak": monthly_portfolio_streak,
                "portfolio_cycles": [e["payload"] for e in events if e["kind"] == "portfolio_cycle"],
                "event_exit_attempts": event_exits,
                "diagnostic_sector_cap_pct": diagnostic_sector_cap,
                "diagnostic_position_cap_pct": diagnostic_position_cap,
                "benchmark_max_equity_weight_pct": 100 * book.share * min(
                    1, book.policy["max_positions"] * book.policy["max_position_pct"] / 100),
                "production_equivalent": False,
                "fingerprint": book.fingerprint, "data": ds.manifest,
                "requested": [start, end], "covered_through": quoted_through,
                "additional_archive_sessions": [str(d) for d in sessions if d not in index_days],
                "stopped": stopped, "missing_sessions": missing, "stale_marks": stale_marks,
                "account": portfolio.metrics(equity, capital), "benchmark_price_etf_cash_mix": benchmark,
                "targets": counts[TARGET], "orders_accepted": counts["order_accepted"],
                "orders_rejected": counts["order_rejected"], "fills": counts["fill"],
                "first_fill_at": min(fill_times, default=None), "last_fill_at": max(fill_times, default=None),
                "risk_events": risk_events,
                "corporate_action_assumptions": assumptions,
                "kill_reason": broker.state.kill_reason,
                "share_adjustments": [e["payload"] for e in events if e["kind"] == "cash_share_adjustment"],
                "sector_sources": [e["payload"]["sector_source"] for e in events if e["kind"] == TARGET],
                "rejections": dict(Counter(r.split("% over the limit", 1)[0].rsplit(" ", 1)[0] if "% over the limit" in r else r
                                           for e in events if e["kind"] == "order_rejected"
                                           for r in e["payload"]["reasons"])),
                "target_skips": dict(Counter(e["payload"]["reason"] for e in events if e["kind"] == SKIP)),
                "positions": {s: p["qty"] for s, p in broker.state.open_positions().items()},
                "costs": round(broker.state.total_costs, 2)}
    finally:
        broker.ledger.close()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("strategy")
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--start", required=True, type=dt.date.fromisoformat)
    p.add_argument("--end", required=True, type=dt.date.fromisoformat)
    p.add_argument("--capital", type=float, default=100000)
    p.add_argument("--diagnostic-sector-cap", type=float,
                   help="Research sensitivity only. Override the sector cap in the in-memory replay.")
    p.add_argument("--diagnostic-position-cap", type=float,
                   help="Research only. Reduce the maximum position size as a percentage of the portfolio sleeve.")
    p.add_argument("--public-event-guards", action="store_true",
                   help="Research only. Exit after public delisting or unresolved corporate-action notices.")
    p.add_argument("--event-guard-profile", type=int, choices=(1, 2, 3, 4), default=1)
    p.add_argument("--monthly-portfolio-streak", action="store_true",
                   help="Research only. Count consecutive losing portfolio months for the streak limit.")
    args = p.parse_args(argv)
    protocol, _ = runner.load_protocol()
    if args.end > data.periods(protocol)["development"][2]:
        p.error("use the development window for this replay")
    ds = data.load(args.root, protocol, "development")
    print(json.dumps(replay(args.root, ds, registry.get(args.strategy), args.start, args.end, args.capital,
                            args.diagnostic_sector_cap, args.diagnostic_position_cap, args.public_event_guards,
                            args.event_guard_profile, args.monthly_portfolio_streak),
                     indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

