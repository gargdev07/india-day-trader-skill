"""Reconcile current-session Kotak trades and inspect protective stop quantity."""

from collections import Counter
from datetime import datetime
import re

from ... import calendar as cal
from .. import orders as O, recovery
from .dryrun import PRODUCTS, SEGMENTS, order_event
from .session import KotakNoDataError, KotakReportError

MAX_READ_SPAN_SECONDS = 10


def _integer(value):
    if type(value) is int:
        return value
    if isinstance(value, str) and re.fullmatch(r"-?[0-9]{1,18}", value):
        return int(value)
    raise KotakReportError("Kotak report contains a missing or invalid quantity")


def _key(row):
    segment, symbol, product = (row.get(field) for field in ("exSeg", "trdSym", "prod"))
    if (segment not in SEGMENTS or product not in PRODUCTS or not isinstance(symbol, str) or
            not symbol.strip() or "|" in symbol):
        raise KotakReportError("Kotak report has an invalid segment, symbol or product")
    return "|".join((segment, symbol, product))


def _orders(rows):
    book = {}
    for row in rows:
        _key(row)
        number = row.get("nOrdNo")
        qty, filled = _integer(row.get("qty")), _integer(row.get("fldQty"))
        if (not isinstance(number, str) or not number.isascii() or not number.isdigit() or number in book or
                qty <= 0 or not 0 <= filled <= qty or row.get("trnsTp") not in ("B", "S")):
            raise KotakReportError("Kotak order report has duplicate IDs or inconsistent order quantities")
        fields = ("nOrdNo", "ordSt", "trdSym", "exSeg", "prod", "trnsTp", "prcTp", "vldt", "GuiOrdId")
        normalized = {name: row.get(name) for name in fields}
        normalized.update(qty=qty, fldQty=filled)
        event = order_event(normalized)
        if (event.status == O.REJECTED and filled) or (event.status == O.FILLED and filled != qty):
            raise KotakReportError("Kotak order status contradicts its fill quantity")
        book[number] = event
    return book


def _positions(rows):
    result = {}
    for row in rows:
        key = _key(row)
        filled_buy, filled_sell = (_integer(row.get(k)) for k in ("flBuyQty", "flSellQty"))
        qty = _integer(row.get("qty"))
        carried = any(_integer(row.get(k, 0)) for k in ("cfBuyQty", "cfSellQty"))
        if key in result or carried or min(filled_buy, filled_sell) < 0 or qty != filled_buy - filled_sell:
            raise KotakReportError("Kotak positions contain duplicate keys, carry-forward or inconsistent quantities")
        result[key] = qty
    return {key: qty for key, qty in result.items() if qty}


def _coverage(book, positions, now):
    remaining = Counter()
    other_working = Counter()
    for order in book:
        sign = 1 if order.side == "BUY" else -1
        key = _key(order.raw), sign
        qty = order.qty - order.filled_qty
        if (order.raw_status == "trigger pending" and order.raw.get("prcTp") in ("SL", "SL-M") and
                order.raw.get("vldt") == "DAY"):
            # Track both sides separately so an entry stop cannot offset an exit stop.
            remaining[key] += qty
        elif order.status in (O.WORKING, O.PARTIALLY_FILLED):
            other_working[key] += qty
    problems = []
    for key in sorted(set(positions) | {key for key, _ in remaining}):
        segment, _, _ = key.split("|")
        qty = positions.get(key, 0)
        sign = -1 if qty > 0 else 1
        covered = remaining[key, sign]
        if qty:
            nse_segment = {"nse_cm": "cash", "nse_fo": "fo"}.get(segment)
            session = cal.session(now.date(), nse_segment) if nse_segment else None
            if session is None or session.open is None or session.close is None or not session.open <= now < session.close:
                problems.append({"position": key, "reason": "outside supported NSE session hours for DAY protection"})
        if covered != abs(qty) or remaining[key, -sign]:
            problems.append({"position": key, "reason": "pending DAY stop quantities do not match exposure",
                             "net_quantity": qty, "opposite_stop_quantity": covered,
                             "other_stop_quantity": remaining[key, -sign]})
        if qty and covered and other_working[key, sign]:
            problems.append({"position": key, "reason": "another working exit could fill alongside the stop",
                             "other_exit_quantity": other_working[key, sign]})
    return problems


def _report_rows(session, kind):
    try:
        return session.account_report(kind)
    except KotakNoDataError:
        return []


def verify(session, ledger, expected_positions, clock=None):
    """Use two reads of the order book to bracket the position report."""
    clock = clock or (lambda: datetime.now(cal.ist()))
    started = cal.to_ist(clock())
    first = _orders(_report_rows(session, "orders"))
    positions = _positions(_report_rows(session, "positions"))
    last = _orders(_report_rows(session, "orders"))
    finished = cal.to_ist(clock())
    if (not session.is_valid() or first != last or not 0 <= (finished - started).total_seconds() <=
            MAX_READ_SPAN_SECONDS or finished.date() != started.date()):
        raise KotakReportError("Kotak reports changed or could not be read in one fresh session window")
    fills = Counter()
    for order in last.values():
        fills[_key(order.raw)] += order.filled_qty if order.side == "BUY" else -order.filled_qty
    if {key: qty for key, qty in fills.items() if qty} != positions:
        raise KotakReportError("Kotak order fills and current-session positions disagree")
    result = recovery.reconcile(
        ledger, started.isoformat(), list(last.values()), expected_positions, positions,
        session_started_at=started.replace(hour=0, minute=0, second=0, microsecond=0),
    )
    protection = _coverage(last.values(), positions, finished)
    result.update(observed_at=finished.isoformat(), open_positions=len(positions), stop_quantity_verified=not protection,
                  protection_problems=protection)
    return result



def _holding_key(segment, symbol):
    if (segment not in ("nse_cm", "bse_cm") or not isinstance(symbol, str)
            or not symbol or symbol != symbol.strip() or "|" in symbol):
        raise KotakReportError("unsupported or invalid cash holding identity")
    return segment + "|" + symbol


def _holding_quantities(quantity, sellable):
    quantity, sellable = _integer(quantity), _integer(sellable)
    if quantity <= 0 or not 0 <= sellable <= quantity:
        raise KotakReportError("inconsistent holding quantities")
    return {"quantity": quantity, "sellable_quantity": sellable}


def expected_holdings(expected):
    """Validate independent whole-account holdings, including blocked units."""
    if not isinstance(expected, dict):
        raise KotakReportError("expected holdings must be a mapping")
    result = {}
    for key, row in expected.items():
        if (not isinstance(key, str) or key.count("|") != 1 or not isinstance(row, dict)
                or set(row) != {"quantity", "sellable_quantity"}):
            raise KotakReportError("expected holdings need segment|symbol and both quantities")
        result[_holding_key(*key.split("|"))] = _holding_quantities(row["quantity"], row["sellable_quantity"])
    return result


def _holdings(rows):
    result = {}
    for row in rows:
        key = _holding_key(row.get("exchangeSegment"), row.get("symbol"))
        alternate = row.get("isAlternateScrip")
        # The API documents blank; the SDK example uses boolean false.
        # Do not silently deduplicate alternate or otherwise ambiguous holdings.
        if (alternate is not False and alternate != "") or key in result:
            raise KotakReportError("alternate or duplicate holdings require independent reconciliation")
        result[key] = _holding_quantities(row.get("quantity"), row.get("sellableQuantity"))
    return result


def verify_holdings(session, expected, clock=None):
    """Two stable authenticated cash-holdings reads; no orders or protection claim."""
    expected = expected_holdings(expected)
    clock = clock or (lambda: datetime.now(cal.ist()))
    started = cal.to_ist(clock())
    first = _holdings(session.account_report("holdings"))
    last = _holdings(session.account_report("holdings"))
    finished = cal.to_ist(clock())
    if (not session.is_valid() or first != last or started.date() != finished.date()
            or not 0 <= (finished - started).total_seconds() <= MAX_READ_SPAN_SECONDS):
        raise KotakReportError("holdings changed or were not read in one fresh session window")
    return {"verified": last == expected, "observed_at": finished.isoformat(),
            "holding_count": len(last), "mismatch_count": sum(last.get(k) != expected.get(k)
                for k in set(last) | set(expected)), "overnight_protection_verified": False}



LIMIT_FIELDS = ("Net", "NotionalCash", "CollateralValue", "MarginUsed")


def expected_limits(row):
    """Exact independently recorded INR balances. Net is not cash-only buying power."""
    from decimal import Decimal
    if not isinstance(row, dict) or set(row) != set(LIMIT_FIELDS):
        raise KotakReportError("limits need Net, NotionalCash, CollateralValue and MarginUsed")
    out = {}
    for field in LIMIT_FIELDS:
        value = row[field]
        if not isinstance(value, str) or not re.fullmatch(r"-?[0-9]{1,15}(?:\.[0-9]{1,2})?", value):
            raise KotakReportError("limits need finite exact decimal INR strings")
        out[field] = Decimal(value)
    return out


def verify_limits(session, expected, clock=None):
    """Compare stable consolidated report to an independent snapshot; never authorize orders."""
    expected = expected_limits(expected)
    clock = clock or (lambda: datetime.now(cal.ist()))
    started = cal.to_ist(clock())
    first = expected_limits(session.account_report("limits"))
    last = expected_limits(session.account_report("limits"))
    finished = cal.to_ist(clock())
    if (not session.is_valid() or first != last or started.date() != finished.date()
            or not 0 <= (finished - started).total_seconds() <= MAX_READ_SPAN_SECONDS):
        raise KotakReportError("limits changed or were not read in one fresh session window")
    mismatches = sorted(k for k in LIMIT_FIELDS if last[k] != expected[k])
    return {"verified": not mismatches, "observed_at": finished.isoformat(),
            "mismatch_fields": mismatches, "cash_only_buying_power_verified": False,
            "entry_authorized": False}
