"""Kotak Neo order adapter: DRY RUN ONLY. It builds the exact requests and parses the documented responses; it has no
code that sends anything (it imports no network module: tests/test_intraday.py checks that). Live trading stays locked.

Verified against Kotak's documentation on 2026-11-14 (Kotak-Neo/Kotak-Neo docs/trading-apis.md, api-reference/
curl-examples.md, troubleshooting.md; the SDK kotak-neo-python v3.0.13 docs place_order.md, order_report.md; kotakneo.com
order-position-streaming and static-ip pages):

  place    POST <baseUrl>/quick/order/rule/ms/place     form field jData (JSON); headers Auth, Sid, neo-fin-key
  modify   POST <baseUrl>/quick/order/vr/modify          jData with "no" (order number)
  cancel   POST <baseUrl>/quick/order/cancel             jData with "on" (order number)
  orders   GET  <baseUrl>/quick/user/orders              order book (ordSt, fldQty, unFldSz, avgPrc, GuiOrdId, rejRsn, ...)
  history  POST <baseUrl>/quick/order/history
  trades   GET  <baseUrl>/quick/user/trades
  positions GET <baseUrl>/quick/user/positions           (flBuyQty, flSellQty, ...)
  holdings GET  <baseUrl>/portfolio/v1/holdings
  stream   wss://<baseUrl host>/realtime                 order and position messages (dedupe on nOrdNo + updRecvTm)

jData fields: am (AMO YES/NO), es (segment), pc (CNC/MIS/NRML/MTF), pt (L/MKT/SL/SL-M), rt (DAY/IOC), pr (price),
tp (trigger), qt, dq, mp, pf "N", ts (trading symbol), tt (B/S); the SDK's `tag` is sent as "ig" and echoed back as
GuiOrdId (its length and uniqueness rules are NOT documented: confirm with Kotak before relying on it).

Re-checked 2026-11-15: trading-apis.md documents place / modify (validity field "vd", token "tk") / cancel, validity DAY
or IOC only, and says bracket and cover orders were discontinued on Trade APIs from 1 Apr 2026. It does not document
order statuses, rate limits, freeze quantities, session expiry or the tag. The older Kotak-Neo/Kotak-neo-api-v2
repository is disabled on GitHub; it is no longer a source.

NOT verified, so NOT implemented: a funds / limits endpoint path, the full list of ordSt values (only examples are
documented), whether a 5xx on place can still mean "placed" (treated as UNKNOWN here), GTT or any multi-day stop, the
tag's uniqueness and preservation (so an unknown outcome is resolved conservatively: orders.lookup_unknown), freeze
quantities (checked only when the caller supplies one).

Facts that shape the design:
  * Market orders are not allowed for retail algo trading (kotakneo.com): Kotak converts them to limits inside a
    protection band. This adapter sends MARKET intent as a marketable LIMIT with an explicit protection_pct instead, so
    the worst price is ours, not an undocumented band.
  * Validity is DAY or IOC only: a broker-side stop (SL-M) lives one day. A CNC position held overnight has NO
    broker-side protection until the stop is placed again the next session (protective_stop() says so).
  * 10 orders a second across APIs; order APIs need a whitelisted static IP and a session created from it.
"""

import json
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal

from ...strategy.sim import tick_size, to_tick
from .. import orders as O

PATHS = {"place": "/quick/order/rule/ms/place", "modify": "/quick/order/vr/modify", "cancel": "/quick/order/cancel",
         "orders": "/quick/user/orders", "history": "/quick/order/history", "trades": "/quick/user/trades",
         "positions": "/quick/user/positions", "holdings": "/portfolio/v1/holdings"}
ORDER_TYPES = {"LIMIT": "L", "MARKET": "MKT", "STOP": "SL-M", "STOP_LIMIT": "SL"}
PRODUCTS = ("CNC", "MIS", "NRML", "MTF")
# exchange segments the place endpoint documents (trading-apis.md; the SDK also accepts nse_com)
SEGMENTS = ("nse_cm", "bse_cm", "nse_fo", "bse_fo", "cde_fo", "mcx_fo", "nse_com")
SIDES = {"BUY": "B", "SELL": "S"}
# ordSt values seen in Kotak's documentation (examples only; anything else is "unknown", never assumed)
STATUSES = {"complete": O.FILLED, "rejected": O.REJECTED, "cancelled": O.CANCELLED, "open": O.WORKING,
            "open pending": O.WORKING, "validation pending": O.WORKING, "put order req received": O.WORKING,
            "modified": O.WORKING, "trigger pending": O.WORKING}
HEADERS = {"accept": "application/json", "Sid": "<session sid>", "Auth": "<session token>", "neo-fin-key": "neotradeapi",
           "Content-Type": "application/x-www-form-urlencoded"}


class DryRunError(ValueError):
    pass


def _tick(x):
    return "%.2f" % x


def _on_grid(x, tick=None):
    """A price must be a whole number of ticks: the instrument's own tick when known, else NSE's price-band tick
    (india_quant.strategy.sim.tick_size)."""
    t = Decimal(repr(tick)) if tick else tick_size(x)
    return (Decimal(repr(x)) / t) == (Decimal(repr(x)) / t).to_integral_value()


def jdata_place(req, protection_pct=0.5):
    """OrderRequest -> the jData dict Kotak's place endpoint takes."""
    if req.side not in SIDES:
        raise DryRunError("side %r" % req.side)
    if req.product not in PRODUCTS:
        raise DryRunError("product %r" % req.product)
    if req.segment not in SEGMENTS:
        raise DryRunError("segment %r (documented: %s)" % (req.segment, ", ".join(SEGMENTS)))
    if not req.symbol or not str(req.symbol).strip():
        raise DryRunError("no trading symbol (Kotak's ts is the scrip master's pTrdSymbol)")
    if not isinstance(req.qty, int) or isinstance(req.qty, bool) or req.qty <= 0:
        raise DryRunError("quantity %r" % (req.qty,))
    if req.lot_size and req.qty % req.lot_size:
        raise DryRunError("quantity %d is not a whole number of lots of %d" % (req.qty, req.lot_size))
    if req.freeze_qty and req.qty > req.freeze_qty:
        raise DryRunError("quantity %d is above the freeze quantity %d (splitting an order is not implemented)" % (
            req.qty, req.freeze_qty))
    otype, price, trigger = req.order_type, req.price, req.trigger
    if otype == "MARKET":                       # retail algo: no market orders; a marketable limit with our own bound
        if not req.ltp:
            raise DryRunError("a market order needs the last price to set its protection limit")
        f = Decimal(repr(protection_pct)) / 100
        raw = float(Decimal(repr(req.ltp)) * (1 + f if req.side == "BUY" else 1 - f))     # exact: no binary rounding
        # on the tick grid, never beyond the cap: a buy rounds down, a sell rounds up
        price = to_tick(raw, tick_size(raw), ROUND_FLOOR if req.side == "BUY" else ROUND_CEILING)
        otype = "LIMIT"
    for name, v in (("price", price), ("trigger", trigger)):
        if v is not None and v != 0 and not _on_grid(v, req.tick):
            raise DryRunError("%s %s is not on the tick grid (%s)" % (name, v, req.tick or tick_size(v)))
    if otype not in ORDER_TYPES:
        raise DryRunError("order type %r" % otype)
    if otype in ("LIMIT", "STOP_LIMIT") and not price:
        raise DryRunError("%s needs a price" % otype)
    if otype in ("STOP", "STOP_LIMIT") and not trigger:
        raise DryRunError("%s needs a trigger" % otype)
    if req.validity not in ("DAY", "IOC"):
        raise DryRunError("validity %r (Kotak: DAY or IOC only)" % req.validity)
    return {"am": "NO", "es": req.segment, "pc": req.product, "pt": ORDER_TYPES[otype], "rt": req.validity,
            "pr": _tick(price) if price else "0", "tp": _tick(trigger) if trigger else "0", "qt": str(req.qty), "dq": "0",
            "mp": "0", "pf": "N", "ts": req.symbol, "tt": SIDES[req.side], "ig": req.tag}


def request(kind, jdata=None):
    """A request as it would be sent (headers with placeholders: no secret is ever in it)."""
    if kind not in PATHS:
        raise DryRunError("unknown request %r" % kind)
    method = "GET" if kind in ("orders", "trades", "positions", "holdings") else "POST"
    out = {"method": method, "path": PATHS[kind], "headers": dict(HEADERS)}
    if jdata is not None:
        out["form"] = {"jData": json.dumps(jdata, separators=(",", ":"))}
    return out


def protective_stop(position_id, symbol, segment, qty, stop, product):
    """The broker-side stop for a long position: a DAY SL-M sell. -> (OrderRequest, warnings)."""
    warn = ["validity DAY: the stop expires at the close and must be placed again each session"]
    if product == "CNC":
        warn.append("CNC held overnight: no broker-side protection between the close and the next session's new stop")
    return O.OrderRequest("%s-stop" % position_id, symbol, segment, "SELL", qty, "STOP", product, trigger=stop), warn


# ---------------------------------------------------------------- responses

def parse_ack(status_code, body, tag):
    """An HTTP status and body (or None for a timeout / connection failure) -> Ack. Only a 200 with stat Ok and an order
    number is accepted; a documented error is rejected; anything else is UNKNOWN (look it up before sending again)."""
    if status_code is None or body is None:
        return O.Ack(O.UNKNOWN, tag, message="no response (timeout or connection failure): look it up by tag first")
    if status_code >= 500 or status_code in (408, 429):
        return O.Ack(O.UNKNOWN, tag, code=str(status_code), message="HTTP %s: the order may or may not be placed" % status_code)
    doc = body if isinstance(body, dict) else {}
    if status_code == 200 and doc.get("stat") == "Ok" and doc.get("nOrdNo"):
        return O.Ack(O.ACCEPTED, tag, broker_order_id=str(doc["nOrdNo"]), message="accepted (not filled)")
    if doc.get("stat") == "Not_Ok" or 400 <= status_code < 500:
        return O.Ack(O.REJECTED, tag, code=str(doc.get("stCode", status_code)), message=str(doc.get("emsg", "")))
    return O.Ack(O.UNKNOWN, tag, code=str(status_code), message="unrecognised response")


def _num(x, cast=float):
    try:
        return cast(x) if x not in (None, "", "--", "NA") else None
    except (TypeError, ValueError):
        return None


def order_event(d):
    """One order-book row or order-stream message -> BrokerOrderEvent."""
    raw = str(d.get("ordSt") or "").strip().lower()
    status = STATUSES.get(raw, "unknown")
    filled = _num(d.get("fldQty"), int) or 0
    qty = _num(d.get("qty"), int)
    if status == O.WORKING and filled and qty and filled < qty:
        status = O.PARTIALLY_FILLED
    tag = d.get("GuiOrdId") or None
    side = {"B": "BUY", "S": "SELL"}.get(str(d.get("trnsTp") or "").upper())
    key = "%s|%s" % (d.get("nOrdNo"), d.get("updRecvTm")) if d.get("updRecvTm") is not None else None
    return O.BrokerOrderEvent(str(d.get("nOrdNo")), status, filled, qty, _num(d.get("avgPrc")), tag, d.get("trdSym"), side,
                              raw, d.get("rejRsn") or None, key, dict(d))


def order_book(body):
    return [order_event(d) for d in (body or {}).get("data") or []]


def positions(body):
    """GET positions -> {trading symbol: net quantity from today's filled buys and sells}. Carry-forward fields are not
    documented, so a position carried from an earlier day is NOT counted here (reconcile it from holdings)."""
    out = {}
    for d in (body or {}).get("data") or []:
        net = (_num(d.get("flBuyQty"), int) or 0) - (_num(d.get("flSellQty"), int) or 0)
        if net:
            out[d.get("trdSym") or d.get("sym")] = out.get(d.get("trdSym") or d.get("sym"), 0) + net
    return out


def stream_message(msg):
    """One order-stream message (already parsed JSON) -> ("order", BrokerOrderEvent) | ("position", dict) | ("other", msg)."""
    kind = msg.get("type")
    data = msg.get("data", msg)
    if kind == "order":
        return "order", order_event(data)
    if kind == "position":
        return "position", data
    return "other", msg


class DryRunRouter(O.OrderRouter):
    """Records what would be sent; sends nothing. Every call returns status dry_run with the request it built."""

    def __init__(self, protection_pct=0.5):
        self.protection_pct = protection_pct
        self.log = []
        self.sent_tags = {}             # tag -> the Ack of its submission: a tag is submitted once

    def submit(self, req):
        if req.tag in self.sent_tags:
            return O.Ack(O.REJECTED, req.tag, message="duplicate: tag %s was already submitted (%s); resolve it from the "
                         "order book (release) before any resend" % (req.tag, self.sent_tags[req.tag].status))
        r = request("place", jdata_place(req, self.protection_pct))
        self.log.append(r)
        ack = O.Ack(O.DRY_RUN, req.tag, message="dry run: nothing was sent", request=r)
        self.sent_tags[req.tag] = ack
        return ack

    def release(self, req, order_book, tag_verified=False):
        """After an UNKNOWN outcome: the request may be submitted again (same tag) only when an order book fetched after
        it proves the order is not at the broker (orders.lookup_unknown). Kotak's tag handling is not documented, so by
        default a same-symbol, same-side, same-quantity order with another tag (or none) also blocks the resend.
        -> True when released; False when the broker has it or it cannot be told (no resend; a person decides)."""
        outcome, _ = O.lookup_unknown(req, order_book, tag_verified)
        if outcome != O.ABSENT:
            return False
        self.sent_tags.pop(req.tag, None)
        return True

    def modify(self, broker_order_id, req):
        if not req.token:
            raise DryRunError("modify needs the instrument token (Kotak's tk is the scrip master's pSymbol)")
        j = dict(jdata_place(req, self.protection_pct), no=str(broker_order_id), tk=str(req.token))
        j["vd"] = j.pop("rt")
        r = request("modify", j)
        self.log.append(r)
        return O.Ack(O.DRY_RUN, req.tag, broker_order_id=str(broker_order_id), message="dry run: nothing was sent", request=r)

    def cancel(self, broker_order_id, req=None):
        r = request("cancel", {"on": str(broker_order_id), "am": "NO"})
        self.log.append(r)
        return O.Ack(O.DRY_RUN, req.tag if req else "", broker_order_id=str(broker_order_id), message="dry run: nothing was sent",
                     request=r)
