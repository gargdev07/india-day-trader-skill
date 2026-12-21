"""Capture monthly decisions prospectively and evaluate them on recorded quotes."""

import argparse
import datetime as dt
import hashlib
import heapq
import json
import math
from pathlib import Path
from types import SimpleNamespace

from .. import calendar as cal, config
from ..intraday.ticks import ACCEPTED
from ..news.risk import NewsGate
from ..news.store import NewsStore
from ..paper.broker import PaperBroker, WORKING
from ..paper.models import Quote
from ..research import data, runner
from ..research.target_replay import _close, cash_rows
from ..research.target_reference import SectorHistory, action_days, mapped_identity, reconcile_share_actions, share_actions
from ..strategy import registry
from .runtime import RunLock
from .target_book import OPEN, OPEN_DONE, TARGET, TargetBook, book_limits


def require_paper_candidate(strategy):
    """Reject unapproved or changed rules before opening a shadow ledger."""
    definition = strategy.definition
    if definition.kind != "cross_sectional" or not getattr(strategy, "HOLD_WHILE_SELECTED", False):
        raise ValueError("target shadow requires a hold-while-selected portfolio strategy")
    status = registry.status_for(definition)
    if status not in book_limits()["allowed_strategy_statuses"]:
        raise ValueError("%s is not approved for paper observation (%s)" % (definition.key(), status))
    return status

SOURCE = "engine_portfolio_quote_source"
SETUP = "engine_portfolio_shadow_setup"
WINDOW = "engine_portfolio_execution_window"


def journal_digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def journal_manifest(day, paths, raw_root=None):
    """Bind the recorded input bytes to a session; raw evidence is optional for local simulations."""
    paths=sorted(set(Path(p) for p in paths))
    names={p.name for p in paths}
    if not paths or len(names)!=len(paths):
        raise ValueError('missing or duplicate quote journal names')
    if raw_root is not None:
        raw_folder=Path(raw_root)/str(day)
        if names!={p.name for p in raw_folder.glob('frames-*.jsonl')}:
            raise ValueError('quote files do not match the raw recorder session')
    files=[]
    for path in paths:
        entry={'file':path.name,'sha256':journal_digest(path)}
        if raw_root is not None:
            entry['raw_sha256']=journal_digest(raw_folder/path.name)
            entry['meta_sha256']=journal_digest((raw_folder/path.name).with_suffix('.meta.json'))
        files.append(entry)
    return files


def cash_archive_digest(root, day):
    return journal_digest(Path(root) / 'validated' / 'cm' / (str(day) + '.parquet'))


def observed_book(quote):
    """Do not substitute a synthetic spread or session volume for depth."""
    prices = (quote.last, quote.bid, quote.ask)
    sizes = (quote.bid_size, quote.ask_size)
    return (all(type(v) in (int, float) and math.isfinite(v) and v > 0 for v in prices)
            and all(type(v) in (int, float) and math.isfinite(v) and v >= 0 and int(v) == v for v in sizes)
            and (quote.volume is None or (type(quote.volume) in (int, float) and math.isfinite(quote.volume)
                                          and quote.volume >= 0 and int(quote.volume) == quote.volume))
            and all(v is None or (type(v) in (int, float) and math.isfinite(v) and v > 0)
                    for v in (quote.upper_band, quote.lower_band))
            and not quote.problem())


def missing_accounted_sessions(capture, through, accounted):
    """Sessions after the initial capture through an inclusive date that lack accounting.

    An unknown calendar is not equivalent to an exchange holiday.
    """
    day = dt.date.fromisoformat(capture) + dt.timedelta(days=1)
    accounted = set(accounted)
    missing = []
    while day <= through:
        primary = cal.primary_session(day)
        if primary is None:
            raise ValueError(f"unverified cash calendar on {day}")
        if primary and str(day) not in accounted:
            missing.append(str(day))
        day += dt.timedelta(days=1)
    return missing


def accounted_sessions(broker):
    """Only sessions with a source, completed opening batch and closing mark."""
    dates = [{e["payload"]["date"] for e in broker.ledger.events(kind)}
             for kind in (SOURCE, OPEN, OPEN_DONE)]
    return set.intersection(set(broker.state.closed_days), *dates)


def _observations(path, session, required):
    """Use verified normalized records derived from the market recorder."""
    last = None
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            instrument = row.get("instrument")
            if row.get("status") != ACCEPTED or not row.get("fresh") or row.get("kind") != "quote":
                continue
            if row.get("segment") != "nse_cm" or instrument not in required:
                continue
            recv = cal.to_ist(dt.datetime.fromisoformat(row["recv"]))
            exchange = cal.to_ist(dt.datetime.fromisoformat(row["exchange_time"]))
            if not session.open <= exchange <= recv < session.close:
                continue
            if last is not None and last > recv:
                raise ValueError("quote file is out of receive order")
            last = recv
            quote = Quote(instrument, exchange, row["ltp"], row.get("bid"), row.get("ask"),
                          row.get("bid_qty"), row.get("ask_qty"), row.get("volume"),
                          row.get("upper_band"), row.get("lower_band"))
            if observed_book(quote):
                yield recv, quote


def observe(book, root, day, paths, *, raw_root=None):
    """Run a captured decision against observed bid/ask events and simulated fills."""
    from . import target_control
    b = book.b
    session = cal.session(day)
    if not book.target or book.target["date"] >= str(day):
        raise ValueError("a capture from a previous completed session is required")
    if cal.primary_session(day) is not True or not session or session.open is None or session.close is None:
        raise ValueError("this session has no verified market hours")
    if b.state.closed_days and str(day) <= max(b.state.closed_days):
        raise ValueError("the shadow book has already closed this or a later session")
    if book.open_days - set(b.state.closed_days):
        raise ValueError("finish reconciling the previous shadow session first")
    if any(e["payload"]["date"] >= str(day) for e in b.ledger.events(SOURCE)):
        raise ValueError("the quote session was already started; reconcile it before continuing")
    accounted = accounted_sessions(b)
    captures = [e["payload"]["date"] for e in b.ledger.events(TARGET)]
    initial = min(captures, default=book.target["date"])
    missing = missing_accounted_sessions(initial, day - dt.timedelta(days=1), accounted)
    if missing:
        raise ValueError("earlier cash sessions require accounting: " + ", ".join(missing))
    held = b.state.open_positions()
    actions = action_days(root).get(day, set())
    prior = day - dt.timedelta(days=1)
    while cal.primary_session(prior) is False:
        prior -= dt.timedelta(days=1)
    if cal.primary_session(prior) is not True:
        raise ValueError("previous cash session is unverified")
    cash_sources = None
    if raw_root is not None:
        cash_sources = {str(d): cash_archive_digest(root, d) for d in (prior, day)}
    previous, close_rows = cash_rows(root, prior), cash_rows(root, day)
    if cash_sources is not None and any(cash_archive_digest(root, d) != digest for d, digest in cash_sources.items()):
        raise ValueError('validated cash archives changed during observation input read')
    if not previous or not close_rows:
        raise ValueError("previous and current validated cash sessions are required")
    verified = share_actions()
    for symbol in held:
        if (symbol in previous and symbol in close_rows and previous[symbol]["isin"] != close_rows[symbol]["isin"]
                and not mapped_identity(day, symbol, previous[symbol]["isin"], close_rows[symbol]["isin"], verified)):
            raise ValueError("held instrument changed identity: %s" % symbol)
    buyable = {s for s, row in previous.items() if row["series"] == "EQ" and s not in actions}

    opened = session.open + dt.timedelta(minutes=1)
    deadline = opened + dt.timedelta(minutes=1)
    paths = sorted(set(paths))
    journal = journal_manifest(day,paths,raw_root)
    raw_count=None
    if raw_root is not None:
        from ..intraday.quote_provenance import verify_opening_quotes
        raw_count=verify_opening_quotes(day,paths,raw_root)
        if raw_count<=0:raise ValueError('raw recorder has no qualifying opening cash quotes')
    streams = [_observations(path, session, book.required_symbols()) for path in paths]
    merged = heapq.merge(*streams, key=lambda event: event[0])
    source_written = False
    quotes = {}
    required_orders, covered_orders = {}, set()
    for recv, quote in merged:
        if recv < opened:
            if not quote.problem():
                old = quotes.get(quote.instrument_id)
                if old is None or old.ts < quote.ts:
                    quotes[quote.instrument_id] = quote
            continue
        if not source_written:
            blocked = reconcile_share_actions(b, day, opened, held, actions, close_rows, verified)
            if blocked:
                raise ValueError("held corporate actions require reconciliation: %s" % ", ".join(blocked))
            required = book.required_symbols()
            age = b.limits["max_quote_age_seconds"]
            missing = sorted(symbol for symbol in required if symbol not in quotes
                             or not 0 <= (opened - quotes[symbol].ts).total_seconds() <= age)
            manual=target_control.status(root)
            b.record(opened, SOURCE, date=str(day), files=journal, target=book.target["date"],
                     raw_opening_quotes=raw_count, cash_sources=cash_sources, manual_entry_control=manual,
                     required_opening_quotes=sorted(required), missing_opening_quotes=missing,
                     opening_model="orders use first-minute quotes; fills use the following minute")
            prior_gate=book.entry_gate
            def controlled(symbol,sid,time):
                if manual["paused"]:
                    return False, ["monthly_manual_entry_pause"], {"manual_entry_control":manual}
                return target_control.entry_gate(root, prior_gate or (lambda *_:(True,[],{})), symbol,sid,time)
            book.entry_gate=controlled
            try:
                book.submit_open(quotes, opened, buyable, book.target["sectors"])
            finally:
                book.entry_gate=prior_gate
            required_orders = {oid: (o["instrument"].id, o["active_from"])
                               for oid, o in b.state.orders.items() if o["status"] in WORKING}
            source_written = True
        if recv >= deadline:
            break
        b.on_quote(quote, recv)
        if b.quotes.get(quote.instrument_id) is quote:
            covered_orders.update(oid for oid, (symbol, active) in required_orders.items()
                                  if symbol == quote.instrument_id and quote.ts >= active)
    if not source_written:
        if book.required_symbols():
            raise ValueError("no usable observations at or after the opening decision time")
        b.record(opened, SOURCE, date=str(day), files=journal, target=book.target["date"],
                 raw_opening_quotes=raw_count, cash_sources=cash_sources, manual_entry_control=manual,
                 required_opening_quotes=[], missing_opening_quotes=[],
                 opening_model="cash-only session; no securities to quote")
        book.submit_open({}, opened, buyable, book.target["sectors"])
    missing_orders = sorted(required_orders.keys() - covered_orders)
    b.record(deadline, WINDOW, date=str(day), required_orders=sorted(required_orders),
             missing_orders=missing_orders)
    nav, stale = _close(b, close_rows, cal.cash_final_close(session) + dt.timedelta(seconds=1))
    return {"session": str(day), "marked_equity": nav, "stale_marks": stale,
            "missing_execution_quotes": missing_orders,
            "open_positions": {s: p["qty"] for s, p in b.state.open_positions().items()},
            "total_costs": round(b.state.total_costs, 2), "kill_reason": b.state.kill_reason}


def first_cash_session(month):
    day = month.replace(day=1)
    while day.month == month.month:
        if cal.primary_session(day) is None:
            return None
        session = cal.session(day)
        if session:
            return day if session.close else None
        day += dt.timedelta(days=1)
    return None


def next_decision_date(today):
    day = today.replace(day=1)
    if day.month == 12:
        day = day.replace(year=day.year + 1, month=1)
    else:
        day = day.replace(month=day.month + 1)
    try:
        return first_cash_session(day)
    except cal.CalendarError:
        return None


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("status", "capture", "observe"))
    p.add_argument("strategy")
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--news", type=Path)
    p.add_argument("--quotes", type=Path, nargs="+")
    p.add_argument("--raw-root", type=Path, help="Raw recorder root for source provenance (required for qualification)")
    p.add_argument("--day", type=dt.date.fromisoformat)
    a = p.parse_args(argv)
    strategy = registry.get(a.strategy)
    now = dt.datetime.now(cal.ist())
    day = a.day or now.date()
    if a.command == "status":
        last = max((f.stem for f in (a.root / "validated" / "cm").glob("????-??-??.parquet")), default=None)
        upcoming = next_decision_date(now.date())
        issues = []
        if upcoming is None:
            issues.append("the next monthly decision has no verified session in the local calendar")
        if last is None or last < str(now.date()):
            issues.append("cash data must be current on the next decision date")
        print(json.dumps({"today_ist": str(now.date()), "cash_data_through": last,
                          "next_decision_date": upcoming, "readiness_issues": issues}, default=str, indent=2))
        return 0
    try:
        require_paper_candidate(strategy)
    except ValueError as exc:
        p.error(str(exc))
    session = cal.session(day)
    if cal.primary_session(day) is not True or not session or session.close is None or now < cal.cash_final_close(session):
        p.error("a verified completed session is required")
    if a.command == "capture" and (day != now.date() or day != first_cash_session(day)):
        p.error("capture must occur on the verified first cash session of the month")
    if a.command == "observe" and (not a.quotes or not a.news or not (a.news / "events.jsonl").is_file()):
        p.error("observe needs normalized quote files and an existing news journal")
    protocol, _ = runner.load_protocol()
    ds = data.load(a.root, protocol, "forward")
    if a.command == "capture" and day != ds.calendar[-1]:
        p.error("the completed cash dataset must include today's session")
    gate = None
    if a.command == "observe":
        news = NewsGate(NewsStore(a.news), config.load("news/news.json"))

        def gate(symbol, sid, time):
            return news.check(SimpleNamespace(instrument_id=symbol, strategy=sid), time)

    home = a.root / "live" / "target_shadow" / strategy.definition.key()
    home.mkdir(parents=True, exist_ok=True)
    lock = RunLock(home / "runner.lock")
    lock.acquire()
    try:
        b = PaperBroker(home / "shadow.sqlite", limits=book_limits(),
                        strategy_status=lambda sid: registry.status_for(strategy.definition)
                        if sid == strategy.definition.id else None)
        try:
            setup = list(b.ledger.events(SETUP))
            if not setup:
                if b.state.capital is not None:
                    raise ValueError("use a dedicated target shadow ledger")
                b.set_capital(100000, now)
                b.record(now, SETUP, strategy=strategy.definition.key(), evidence="isolated shadow")
            book = TargetBook(b, strategy, entry_gate=gate)
            if a.command == "capture":
                if book.target and book.target["date"] < str(day):
                    captures = [e["payload"]["date"] for e in b.ledger.events(TARGET)]
                    accounted = accounted_sessions(b)
                    missing = missing_accounted_sessions(min(captures), day, accounted)
                    if missing:
                        raise ValueError("earlier cash sessions require accounting: " + ", ".join(missing))
                if (book.target and book.target["date"] < str(day) and day in strategy.rebalance_dates(ds.calendar)
                        and str(day) not in b.state.closed_days):
                    raise ValueError("process the closing session before capturing a replacement target")
                labels, source = SectorHistory(a.root).as_of(now)
                book.decide(ds, day, now, sectors=labels, sector_source=source)
                result = book.target
            else:
                result = observe(book, a.root, day, a.quotes,raw_root=a.raw_root)
            print(json.dumps(result, indent=2, default=str))
        finally:
            b.ledger.close()
    finally:
        lock.release()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

