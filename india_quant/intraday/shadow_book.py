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
from .runtime import InstrumentMaster, IntradayRuntime, load_intraday_config, nse_sectors

log = logging.getLogger("india_quant.intraday.shadow")
REGISTRY_INTRADAY = ("orb_15m", "vwap_reclaim", "intraday_mean_reversion", "gap_and_go")


def shadow_strategies(icfg=None):
    """The strategy ids the shadow book runs (config/intraday/intraday.json "shadow", fix plan B12)."""
    icfg = icfg or load_intraday_config()
    return tuple((icfg.get("shadow") or {}).get("strategies") or ())


def retired(icfg=None):
    """{strategy id: why} for the intraday strategies retired from the books (fix plan B12)."""
    icfg = icfg or load_intraday_config()
    return dict((icfg.get("shadow") or {}).get("retired") or {})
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
    want = _previous_session(day)
    if want is not None and last != want:
        # the nightly data run has not published the previous session (failed or late): an older close would make every
        # gap wrong without a word, so gap_and_go gets nothing and does not signal (seen as "no previous close")
        log.warning("previous_closes: the cash data ends %s, not the previous session %s: gap_and_go gets no closes",
                    last, want)
        return {}
    return {s: c for d, s, c in zip(t["date"], t["symbol"], t["close_raw"]) if d == last and c}


def _previous_session(day):
    """The last NSE session before `day` (special sessions included), or None if the calendar cannot say."""
    from .. import calendar as cal
    d = day
    for _ in range(15):
        d = d - _dt.timedelta(days=1)
        try:
            if cal.session(d) is not None:
                return d
        except Exception:
            return None
    return None


def shadow_intraday_config(day, data_root=DATA_ROOT):
    """The intraday configuration plus the REGISTERED intraday research strategies its "shadow" list names, on 5-minute
    candles, for this book only (config/intraday/intraday.json is unchanged)."""
    icfg = copy.deepcopy(load_intraday_config())
    prev = previous_closes(day, data_root)
    for sid in (x for x in REGISTRY_INTRADAY if x in shadow_strategies(icfg)):
        icfg["strategies"].append({"id": sid, "type": "registry_intraday", "registry_id": sid, "enabled": True,
                                   "timeframe": "5m", "instruments": None, "instrument_classes": ["EQUITY"],
                                   "params": {"max_quote_age_seconds": 10.0},
                                   "prev_close": prev if sid == "gap_and_go" else {},
                                   "note": "REGISTERED research strategy, NOT APPROVED: shadow book only",
                                   "news": {"mode": "filter"}})
    return icfg


def shadow_config():
    from ..engine.engine import load_config
    cfg = copy.deepcopy(load_config())
    cfg["shadow_unapproved"] = list(shadow_strategies())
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


STOPPED = "PAPER RUNTIME STOPPED"


def main_runtime_stopped(feed_home, day):
    """Did the CURRENT live recorder switch its paper runtime (the main book) off? The recorder keeps recording and
    writes ALERT.txt; a recorder restarted later replays the day itself, so only an alert written after the running
    recorder started counts. -> (bool, detail)."""
    d = Path(feed_home) / day.isoformat()
    try:
        alert = (d / "ALERT.txt").read_text(encoding="utf-8")
        status = json.loads((d / "status.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, "no alert"
    lines = [x for x in alert.splitlines() if STOPPED in x]
    if not lines:
        return False, "no runtime alert"
    at = lines[-1].split(" ", 1)[0]
    started = status.get("started") or ""
    try:
        if _dt.datetime.fromisoformat(at) < _dt.datetime.fromisoformat(started):
            return False, "the alert is older than the running recorder (%s < %s)" % (at, started)
    except ValueError:
        return False, "unreadable alert time"
    return True, lines[-1]


def main_book_followable(feed_home, day):
    """May a journal follower own the MAIN book now? Fix plan B17: yes when the live recorder records only
    (status.json paper_runtime "none", the supervisor's default), or when its own runtime reported itself stopped.
    -> (bool, detail), or (None, detail) when status.json exists but could not be read. One writer per ledger: never
    while a recorder still runs its own book."""
    from ..data.atomic import read_json
    p = Path(feed_home) / day.isoformat() / "status.json"
    status = read_json(p)
    if status is None:
        if p.exists():                   # there, but unreadable even after retries: undecided, the caller changes nothing
            return None, "the recorder's status.json could not be read"
        status = {}
    if status.get("paper_runtime") == "none":
        return True, "the recorder records only (fix plan B17)"
    return main_runtime_stopped(feed_home, day)


def run(home, feed_home, day, until=None, news_gate=None, poll_seconds=2.0, sleep=time.sleep, clock=None, once=False,
        data_root=DATA_ROOT, main=False):
    """Follow the day's journals into the shadow runtime until `until` (IST datetime). -> the final telemetry.
    main=True: the MAIN paper book instead (its own configuration and activation gate, nothing shadow), used when the
    live recorder's own runtime stopped: it catches up from the journal; events the ledger already has are refused."""
    master = InstrumentMaster.from_journal_home(feed_home, day, sectors=nse_sectors(data_root))
    if main:
        rt = IntradayRuntime(home, master, source="live", news_gate=news_gate)
    else:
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
                    if time.monotonic() - last_tel >= 5:     # a long catch-up still reports (20 Nov 2026: a follower
                        rt.write_telemetry()                 # restarted mid-day replayed the journal for ~50 s silent)
                        last_tel = time.monotonic()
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
