"""The intraday SHADOW book: the unapproved candidate strategies trading SIMULATED orders on the live feed.

    python -m india_quant.intraday shadow [--until 15:40] [--home H] [--feed-home F] [--date D]

Requested by the user on 2026-11-16. It follows the journals the live recorder writes (python -m india_quant.intraday
live must be running; no second Kotak login), and feeds every entry into its OWN paper runtime:

  * its own home (default <repository>/../paper_intraday_shadow): its own ledger, never the main paper book's
    (../paper_intraday) or the daily engine's (../paper_engine); both are refused
  * the engine configuration gains "shadow_unapproved": the candidate strategies below may place simulated orders,
    each recorded with status SHADOW_UNAPPROVED and the reason "SHADOW: unapproved research strategy"
  * nothing is approved, no registry status or verdict changes, the main book's activation gate is untouched
  * the same risk limits, costs, news gate and exits as the main book; orders are simulated by the paper broker and
    nothing can reach Kotak (there is no order code that could)

Started late, it first replays the day's journals from their start, so a book started at 11:00 still sees 09:15.
"""

import base64
import copy
import datetime as _dt
import json
import logging
import time
from pathlib import Path

from ..broker import journal as J
from . import strategies as S
from .runtime import InstrumentMaster, IntradayRuntime, load_intraday_config

log = logging.getLogger("india_quant.intraday.shadow")
REGISTRY_INTRADAY = ("orb_15m", "vwap_reclaim", "intraday_mean_reversion", "gap_and_go")
SHADOW_STRATEGIES = ("intraday_orb", "intraday_orb_volume", "intraday_vwap_reclaim") + REGISTRY_INTRADAY
DATA_ROOT = Path(__file__).resolve().parents[3] / "qdata"


def previous_closes(day, data_root=DATA_ROOT):
    """{symbol: as-traded close of the last session before `day`} from qdata's processed cash table (read only), for
    gap_and_go's gap. {} when the table is missing: gap_and_go then never signals."""
    p = Path(data_root) / "processed" / "cash_eq_adjusted.parquet"
    if not p.exists():
        return {}
    import pyarrow.parquet as pq
    t = pq.read_table(p, columns=["date", "symbol", "close_raw"], filters=[("date", "<", day)]).to_pydict()
    if not t["date"]:
        return {}
    last = max(t["date"])
    return {s: c for d, s, c in zip(t["date"], t["symbol"], t["close_raw"]) if d == last and c}


def shadow_intraday_config(day, data_root=DATA_ROOT):
    """The intraday configuration plus the four REGISTERED intraday research strategies, on 5-minute candles, for this
    book only (config/intraday/intraday.json is unchanged)."""
    icfg = copy.deepcopy(load_intraday_config())
    prev = previous_closes(day, data_root)
    for sid in REGISTRY_INTRADAY:
        icfg["strategies"].append({"id": sid, "type": "registry_intraday", "registry_id": sid, "enabled": True,
                                   "timeframe": "5m", "instruments": None, "instrument_classes": ["EQUITY"],
                                   "params": {"square_off": "15:10", "max_quote_age_seconds": 10.0},
                                   "prev_close": prev if sid == "gap_and_go" else {},
                                   "note": "REGISTERED research strategy, NOT APPROVED: shadow book only",
                                   "news": {"mode": "filter"}})
    return icfg


def shadow_config():
    from ..engine.engine import load_config
    cfg = copy.deepcopy(load_config())
    cfg["shadow_unapproved"] = list(SHADOW_STRATEGIES)
    return cfg


def _parse(line):
    e = json.loads(line)
    if e.get("k") == J.BINARY:
        e["d"] = base64.b64decode(e["d"])
    return e


class Follower:
    """Reads only complete new lines of each journal file, in order: a line still being written is read next time."""

    def __init__(self):
        self.offsets, self.lines = {}, {}

    def new_entries(self, path):
        path = Path(path)
        off = self.offsets.get(path.name, 0)
        with open(path, "rb") as fh:
            fh.seek(off)
            chunk = fh.read()
        end = chunk.rfind(b"\n") + 1
        self.offsets[path.name] = off + end
        out = []
        for raw in chunk[:end].decode("utf-8").splitlines():
            if not raw.strip():
                continue
            self.lines[path.name] = self.lines.get(path.name, 0) + 1
            try:
                out.append((self.lines[path.name], _parse(raw)))
            except (ValueError, KeyError, TypeError) as err:
                log.warning("%s line %d unreadable: %s", path.name, self.lines[path.name], err)
        return out


def run(home, feed_home, day, until=None, news_gate=None, poll_seconds=2.0, sleep=time.sleep, clock=None, once=False,
        data_root=DATA_ROOT):
    """Follow the day's journals into the shadow runtime until `until` (IST datetime). -> the final telemetry."""
    master = InstrumentMaster.from_journal_home(feed_home, day)
    rt = IntradayRuntime(home, master, intraday_cfg=shadow_intraday_config(day, data_root), engine_cfg=shadow_config(),
                         source="live", news_gate=news_gate)  # the live feed; the ledger is the shadow book's own
    from .. import calendar as cal
    clock = clock or (lambda: _dt.datetime.now(cal.ist()))
    follower, seen_meta, started, last_tel = Follower(), set(), False, 0.0
    try:
        while True:
            d = Path(feed_home) / day.isoformat()
            for p in sorted(d.glob("frames-*.meta.json")) if d.exists() else []:
                if p.name not in seen_meta:
                    master.add_meta(json.loads(p.read_text(encoding="utf-8")))
                    seen_meta.add(p.name)
            for f in J.day_files(feed_home, day):
                entries = follower.new_entries(f)
                if not entries:
                    continue
                if not started:
                    rt.start(_dt.datetime.fromtimestamp(entries[0][1]["t"] / 1e9, cal.ist()))
                    started = True
                if rt.file != f.name:                    # begin_file rewrites the normalized log: once per file
                    rt.begin_file(f.name, day.isoformat())
                for n, e in entries:
                    rt.feed(e["k"], e["t"], e["d"], {"file": f.name, "line": n})
            if started and time.monotonic() - last_tel >= 5:
                rt.write_telemetry()
                last_tel = time.monotonic()
            if once or (until is not None and clock() >= until):
                break
            sleep(poll_seconds)
        if started:
            rt.write_telemetry()
        return rt.telemetry() if started else None
    finally:
        rt.close()
