"""Persist order submission intents and reconcile them against a saved broker snapshot."""

import argparse
import json
import sqlite3
from datetime import datetime
from pathlib import Path

from . import orders as O
from ..paper.ledger import Ledger, LedgerError

INTENT = "broker_submit_intent"
ACK = "broker_submit_ack"
_ORDER_STATES = {O.WORKING, O.PARTIALLY_FILLED, O.FILLED, O.CANCELLED, O.REJECTED}


def _timestamp(value):
    when = datetime.fromisoformat(value)
    if when.utcoffset() is None:
        raise ValueError("broker timestamps require a timezone")
    return when


def _submissions(ledger):
    intents, acks = {}, {}
    for event in ledger.events():
        kind, data = event["kind"], event["payload"]
        if kind == INTENT:
            request = O.OrderRequest(**data)
            if request.tag in intents:
                raise ValueError("duplicate order intent in the ledger")
            intents[request.tag] = (request, _timestamp(event["at"]))
        elif kind == ACK:
            tag = data["tag"]
            if tag not in intents or tag in acks:
                raise ValueError("acknowledgment has no unique submission intent")
            acks[tag] = (data, _timestamp(event["at"]))
        else:
            raise ValueError("use a dedicated broker submission ledger")
    return intents, acks


def reserve(ledger, request, at):
    """Commit the submission intent before calling a transport. A failed commit grants no reservation."""
    when = _timestamp(at)
    intents, _ = _submissions(ledger)
    if request.tag in intents:
        raise ValueError("order was already reserved and must be reconciled")
    if type(request.qty) is not int or request.qty <= 0 or not all(
            (request.order_id, request.symbol, request.segment, request.side in ("BUY", "SELL"))):
        raise ValueError("invalid submission intent")
    ledger.append(when.isoformat(), INTENT, O.as_dict(request))


def record_ack(ledger, ack, at):
    when = _timestamp(at)
    intents, acks = _submissions(ledger)
    if ack.tag not in intents or ack.tag in acks or when < intents[ack.tag][1]:
        raise ValueError("acknowledgment has no eligible submission intent")
    if ack.status not in (O.ACCEPTED, O.REJECTED, O.UNKNOWN) or (ack.status == O.ACCEPTED and not ack.broker_order_id):
        raise ValueError("invalid broker acknowledgment")
    ledger.append(when.isoformat(), ACK, {"tag": ack.tag, "status": ack.status, "broker_order_id": ack.broker_order_id})


def reconcile(ledger, observed_at, order_book, expected_positions, broker_positions, *, session_started_at=None):
    """Compare dated evidence. A missing order is inconclusive even if the broker reports no positions."""
    observed = _timestamp(observed_at)
    intents, acks = _submissions(ledger)
    order_ids = set()
    problems, matched = [], []
    for tag, (req, submitted_at) in intents.items():
        ack, ack_at = acks.get(tag, ({}, submitted_at))
        outcome, event = O.lookup_unknown(req, order_book)
        if session_started_at is not None and min(submitted_at, ack_at) < session_started_at:
            problems.append({"tag": tag, "reason": "submission predates the account snapshot session"})
        elif observed <= max(submitted_at, ack_at):
            problems.append({"tag": tag, "reason": "snapshot predates submission or acknowledgment"})
        elif ack.get("status") == O.REJECTED and outcome != O.FOUND and not event:
            continue
        elif outcome != O.FOUND:
            problems.append({"tag": tag, "reason": "submission outcome is uncertain"})
        elif (event.broker_order_id in order_ids or
              ack.get("broker_order_id") not in (None, event.broker_order_id) or
              (event.symbol, event.side, event.qty) != (req.symbol, req.side, req.qty) or
              (session_started_at is not None and
               (event.raw.get("exSeg"), event.raw.get("prod")) != (req.segment, req.product)) or
              ack.get("status") == O.REJECTED or event.status not in _ORDER_STATES or
              type(event.filled_qty) is not int or not 0 <= event.filled_qty <= req.qty or
              (event.status == O.FILLED and event.filled_qty != req.qty)):
            problems.append({"tag": tag, "reason": "broker order contradicts the submission record"})
        else:
            order_ids.add(event.broker_order_id)
            matched.append({"tag": tag, "broker_order_id": event.broker_order_id,
                            "status": event.status, "filled_qty": event.filled_qty})
    if order_book is None:
        problems.append({"reason": "order book is missing"})
    elif any(o.broker_order_id not in order_ids and (o.filled_qty or o.status not in (O.CANCELLED, O.REJECTED))
             for o in order_book):
        problems.append({"reason": "broker has unmatched orders or fills"})
    if any(not isinstance(p, dict) or any(not isinstance(k, str) or not k or type(v) is not int
                                         for k, v in p.items())
           for p in (expected_positions, broker_positions)):
        problems.append({"reason": "position snapshots are missing or invalid"})
    else:
        problems.extend(O.reconcile(expected_positions, broker_positions))
    return {"reconciled": not problems, "problems": problems, "orders": matched}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--snapshot", type=Path, required=True)
    args = parser.parse_args(argv)
    ledger = None
    try:
        snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
        rows = snapshot.get("orders")
        book = None if rows is None else [O.BrokerOrderEvent(**row) for row in rows]
        ledger = Ledger(args.ledger, read_only=True)
        result = reconcile(ledger, snapshot["observed_at"], book, snapshot.get("expected_positions"),
                           snapshot.get("broker_positions"))
    except (OSError, KeyError, TypeError, ValueError, AttributeError, sqlite3.Error, LedgerError) as exc:
        result = {"reconciled": False, "problems": [{"reason": str(exc)}], "orders": []}
    finally:
        if ledger is not None:
            ledger.close()
    print(json.dumps(result, indent=2))
    return 0 if result["reconciled"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
