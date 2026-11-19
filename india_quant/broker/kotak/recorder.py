"""The step-1 recorder: Kotak's live market data into the journal, and nothing else.

No engine, no strategy, no order: the recorder logs in, subscribes, and writes every frame, text message, control
message and lifecycle event to <home>/<day>/frames-*.jsonl until the stop time. <home>/<day>/status.json (rewritten
atomically every few seconds) says what it is doing; report.py turns the journal into the measurements.
"""

import asyncio
import datetime as _dt
import json
import logging
import time
from pathlib import Path

from ... import calendar as cal
from ...data.atomic import publish_text
from ...live.runtime import LockHeld, RunLock
from .. import journal as J
from . import protocol as P
from .feed import KotakFeed

log = logging.getLogger("india_quant.broker.kotak.recorder")


class Recorder:
    def __init__(self, home, session, instruments, mode="scrips", indices=(), until=None, connector=None,
                 clock_ns=time.time_ns, status_every=5.0, feed_kwargs=None, sink=None, universe=None):
        self.home = Path(home)
        self.session = session
        self.instruments = list(instruments)
        self.indices = list(indices)
        self.mode = mode
        self.until = until
        self.clock_ns = clock_ns
        self.status_every = status_every
        self.connector = connector
        self.feed_kwargs = feed_kwargs or {}
        # sink(kind, recv_ns, data, source): every journaled entry, after it is on disk (the intraday paper runtime).
        # A sink failure is isolated: the recording goes on, the sink is not called again, and the failure is said.
        self.sink = sink
        self.sink_failed = None
        self.universe = universe              # broker.universe.build(): each instrument's class, in the journal's meta
        self.journal = None
        self.feed = None
        self.stats = {"frames": 0, "text": 0, "sent": 0, "ticks": 0, "decode_problems": 0, "last_status": None,
                      "per_instrument": {}}
        self.started_ns = None

    # ---------------------------------------------------------------- journal sink

    def _entry(self, kind, recv_ns, data):
        seq = self.journal.write(kind, recv_ns, data)
        if self.sink is not None and self.sink_failed is None:
            try:
                self.sink(kind, recv_ns, data, {"file": self.journal.path.name, "line": seq})
            except Exception as err:
                self.sink_failed = "%s: %s" % (type(err).__name__, err)
                log.exception("the intraday runtime failed; recording continues without it")
                self.journal.write(J.STATUS, recv_ns, {"state": "runtime_failed", "detail": self.sink_failed})
                self.alert("PAPER RUNTIME STOPPED (%s). Recording continues; restart to resume paper trading from the "
                           "journal." % self.sink_failed)
        if kind == J.BINARY:
            self.stats["frames"] += 1
            # the frame is already in the journal: the live decode only feeds status.json, and a decoder fault here must
            # never look like a lost connection (it is counted, journaled once, and the recording goes on)
            try:
                ticks, problems = P.decode_frame(data, self.feed.dividers, recv_ns, self.feed.symbols)
            except Exception as err:
                self.stats["decode_errors"] = self.stats.get("decode_errors", 0) + 1
                if self.stats["decode_errors"] == 1:
                    log.exception("live decode failed (the raw frame is recorded)")
                    self.journal.write(J.STATUS, recv_ns, {"state": "decode_error", "detail": "%s: %s" % (type(err).__name__, err)})
                return
            self.stats["decode_problems"] += len(problems)
            for t in ticks:
                if t.token is None:
                    continue
                self.stats["ticks"] += 1
                s = self.stats["per_instrument"].setdefault("%s|%s" % (t.segment, t.token), {"symbol": t.symbol, "ticks": 0})
                s["ticks"] += 1
                s["symbol"] = s["symbol"] or t.symbol
                s["last_recv"] = _dt.datetime.fromtimestamp(recv_ns / 1e9, cal.ist()).isoformat(timespec="seconds")
                s["ltp"] = t.ltp
                s["exchange_time_raw"] = t.exchange_time_raw
        elif kind == J.TEXT:
            self.stats["text"] += 1
        elif kind == J.SENT:
            self.stats["sent"] += 1
        elif kind == J.STATUS:
            self.stats["last_status"] = {"state": data["state"], "detail": data.get("detail", ""),
                                         "at": _dt.datetime.fromtimestamp(recv_ns / 1e9, cal.ist()).isoformat(timespec="seconds")}
            if data["state"] in ("auth_failed", "gave_up"):
                self.alert("RECORDING STOPPED: %s. Log in again (a fresh TOTP) and restart the recorder." % (
                    data.get("detail") or data["state"]))

    def alert(self, text):
        """The recorder cannot continue without a person: say so loudly (terminal bell, console, ALERT.txt in the day's
        folder). Nothing else watches an unattended recording."""
        log.error(text)
        try:
            print("\a\a\a\n" + "!" * 100 + "\n" + text + "\n" + "!" * 100, flush=True)
            publish_text(self.journal.dir / "ALERT.txt", "%s %s\n" % (
                _dt.datetime.fromtimestamp(self.clock_ns() / 1e9, cal.ist()).isoformat(timespec="seconds"), text))
        except Exception:
            pass

    def _write_status(self, state):
        doc = {"state": state, "pid": __import__("os").getpid(), "journal": self.journal.path.name if self.journal else None,
               "started": _dt.datetime.fromtimestamp(self.started_ns / 1e9, cal.ist()).isoformat(timespec="seconds"),
               "until": self.until.isoformat() if self.until else None,
               "written": _dt.datetime.fromtimestamp(self.clock_ns() / 1e9, cal.ist()).isoformat(timespec="seconds"),
               "connected": bool(self.feed and self.feed.connected), "reconnects": self.feed.reconnects if self.feed else 0,
               "subscriptions": len(self.feed.wanted) if self.feed else 0, "dividers": self.feed.dividers if self.feed else {},
               "stats": self.stats, "runtime_failed": self.sink_failed,
               "paper_runtime": "inside" if self.sink is not None else "none"}   # fix plan B17: "none" = recorder only
        try:
            publish_text(self.journal.dir / "status.json", json.dumps(doc, indent=1, default=str))
            self.stats.pop("status_write_error", None)
        except OSError as err:            # the file is open elsewhere (Windows): the recording matters more than its status
            self.stats["status_write_error"] = str(err)
            log.warning("status.json not written: %s", err)

    # ---------------------------------------------------------------- run

    async def _main(self, stop):
        self.feed = KotakFeed(self.session, self._entry, connector=self.connector, clock_ns=self.clock_ns, **self.feed_kwargs)
        await self.feed.subscribe(self.instruments, self.mode)
        if self.indices:
            await self.feed.subscribe(self.indices, "index")

        async def stop_at_time():
            while not stop.is_set():
                if self.until is not None and _dt.datetime.fromtimestamp(self.clock_ns() / 1e9, cal.ist()) >= self.until:
                    self.until_reached = True
                    stop.set()
                    break
                await asyncio.sleep(1.0)

        async def status_loop():
            while not stop.is_set():
                self._write_status("recording")
                try:
                    await asyncio.wait_for(stop.wait(), timeout=self.status_every)
                except (asyncio.TimeoutError, TimeoutError):
                    pass

        timer = asyncio.create_task(stop_at_time())
        writer = asyncio.create_task(status_loop())
        try:
            reason = await self.feed.run(stop)
        finally:
            stop.set()
            for t in (timer, writer):
                t.cancel()
            await asyncio.gather(timer, writer, return_exceptions=True)
        return reason

    def run(self, stop=None):
        """Record until the stop time, a stop request, Ctrl+C, or a session that can no longer authenticate. -> reason."""
        lock = RunLock(self.home / "recorder.lock")
        try:
            lock.acquire()
        except LockHeld as e:
            raise LockHeld("another recorder holds %s: %s" % (self.home, e)) from None
        self.started_ns = self.clock_ns()
        self.journal = J.JournalWriter(self.home, clock_ns=self.clock_ns)
        meta = {"broker": "kotak", "mode": self.mode, "journal": self.journal.path.name,
                "instruments": [{"key": i.key, "symbol": i.symbol} for i in self.instruments],
                "indices": [{"key": i.key, "symbol": i.symbol} for i in self.indices],
                "until": self.until.isoformat() if self.until else None, "feed_url": self.session.feed_url}
        if self.universe is not None:
            meta["universe"] = {k: {f: e.get(f) for f in ("symbol", "class", "reason", "isin", "orderable", "eligible")}
                                for k, e in self.universe["instruments"].items()}
        publish_text(self.journal.path.with_suffix(".meta.json"), json.dumps(meta, indent=1))
        reason = "interrupted"
        self.until_reached = False

        async def go():
            ev = stop or asyncio.Event()
            return await self._main(ev)

        try:
            reason = asyncio.run(go())
            if self.until_reached and reason == "stop requested":
                reason = "until reached"
        except KeyboardInterrupt:
            reason = "interrupted (Ctrl+C)"
        except Exception as err:
            reason = "failed: %s: %s" % (type(err).__name__, err)
            raise
        finally:
            try:
                self._end_marker(reason)
                self._write_status("stopped: %s" % reason)
            finally:
                self.journal.close()
                lock.release()
        return reason

    def _end_marker(self, reason):
        """The last journal entry of a run that ended under the recorder's control. A run whose journal lacks it ended
        some other way (killed, power loss, sleep): report.py tells the two apart and never calls the latter complete."""
        now = self.clock_ns()
        self.journal.write(J.STATUS, now, {
            "state": "recording_end", "detail": reason, "reason": reason, "until_reached": bool(self.until_reached),
            "until": self.until.isoformat() if self.until else None,
            "at": _dt.datetime.fromtimestamp(now / 1e9, cal.ist()).isoformat(timespec="seconds")})
