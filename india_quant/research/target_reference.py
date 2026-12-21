"""Point-in-time reference inputs for the monthly cash book."""

import csv
import datetime as dt
import io
import json
from collections import defaultdict
from pathlib import Path

from .. import config
from ..data.store import RawStore


class SectorHistory:
    def __init__(self, root):
        self.store = RawStore(root)
        directory = self.store.root / "nse" / "reference"
        self.snapshots = []
        for path in directory.glob("ind_nifty500list_*.meta.json"):
            meta = json.loads(path.read_text(encoding="utf-8"))
            if meta["status"] != "ok":
                continue
            day = dt.date.fromisoformat(meta["key"].removeprefix("ind_nifty500list_").removesuffix(".csv"))
            received = dt.datetime.fromisoformat(meta["retrieved_at"])
            if received.tzinfo is None:
                raise ValueError("sector snapshot has no timezone")
            self.snapshots.append((received, day, meta))
        self.cache = {}

    def as_of(self, now):
        eligible = [row for row in self.snapshots if row[0] <= now and row[1] <= now.date()]
        if not eligible:
            return {}, None
        _, _, meta = max(eligible, key=lambda row: (row[1], row[0], row[2]["version"]))
        digest = meta["sha256"]
        if digest not in self.cache:
            text = self.store.read("nse", "reference", meta["key"], meta).decode("utf-8-sig")
            self.cache[digest] = {r["Symbol"].strip(): r["Industry"].strip() for r in csv.DictReader(io.StringIO(text))
                                  if r.get("Symbol") and r.get("Industry")}
        return self.cache[digest], {k: meta[k] for k in ("key", "retrieved_at", "version", "sha256")}


def share_actions():
    actions = {}
    for row in config.load("research/cash_share_actions.json")["actions"]:
        key = dt.date.fromisoformat(row["ex_date"]), row["symbol"]
        if key in actions:
            raise ValueError("duplicate verified cash share adjustment: %s %s" % key)
        actions[key] = row
    return actions


def event_notices(profile=1):
    if profile not in (1, 2, 3, 4):
        raise ValueError("unknown event guard profile")
    config_doc = config.load("research/cash_event_notices.json")
    notices = []
    for row in config_doc["notices"]:
        announced = dt.date.fromisoformat(row["announced"])
        last = dt.date.fromisoformat(row["last_trading_day"])
        if announced >= last or not row.get("isin") or not row.get("source"):
            raise ValueError("invalid delisting notice")
        notices.append((announced, row))
    for row in config_doc.get("unresolved_action_notices", []):
        if row.get("profile", 1) > profile:
            continue
        announced = dt.date.fromisoformat(row["announced"])
        if not row.get("symbol") or not row.get("source") or row.get("resume_from"):
            raise ValueError("unresolved action notice must remain quarantined")
        notices.append((announced, row))
    return notices


def announced_events(day, notices):
    """Exclude the announcement date itself when its publication time is unknown."""
    return {row["symbol"]: row for announced, row in notices if announced < day}


def action_days(root):
    import pyarrow.parquet as pq

    path = Path(root) / "processed" / "corporate_actions.parquet"
    if not path.is_file():
        raise ValueError("corporate action coverage is required for raw-price replay")
    events = defaultdict(set)
    for row in pq.read_table(path, columns=["date", "symbol", "kind"]).to_pylist():
        # Only price-affecting share events require quantity reconciliation. ISIN-only events are
        # checked by mapped_identity when the instrument identifier actually changes.
        if row["kind"] == "split_bonus":
            events[row["date"]].add(row["symbol"])
    # The official event also counts if the price-based detector missed it.
    for day, symbol in share_actions():
        events[day].add(symbol)
    return events


def mapped_identity(day, symbol, old, new, verified):
    action = next((a for (ex_date, s), a in verified.items()
                   if s == symbol and a["kind"] == "split" and a["old_isin"] == old
                   and a["isin"] == new and dt.date.fromisoformat(a["tradable_from"]) == day), None)
    return action is not None


def reconcile_share_actions(broker, day, now, held, events, rows, verified):
    """Apply verified whole-share adjustments before the first ex-date quote."""
    blocked, ready = [], []
    for symbol in sorted(held.keys() & events):
        action = verified.get((day, symbol))
        valid_isins = {action["isin"]} if action else set()
        if action and action["kind"] == "split":
            # Some exchange files carry the old ISIN on the ex-date and switch it on the next session.
            valid_isins.add(action["old_isin"])
        if action is None or rows.get(symbol, {}).get("isin") not in valid_isins:
            blocked.append(symbol)
            continue
        # A split ratio describes the total post-split shares. A bonus ratio
        # describes additional shares issued for each existing share.
        numerator = action["new_shares"] - (action["per_shares"] if action["kind"] == "split" else 0)
        if action["kind"] not in ("split", "bonus") or numerator <= 0 or action["per_shares"] <= 0:
            blocked.append(symbol)
            continue
        qty = held[symbol]["qty"] * numerator
        if qty % action["per_shares"]:
            blocked.append(symbol)
            continue
        ready.append((symbol, qty // action["per_shares"], action))
    if not blocked:
        for symbol, additional_qty, action in ready:
            broker.record_cash_share_adjustment(symbol, additional_qty, action, now)
    return blocked

