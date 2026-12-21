"""The engine as an independent process: one per home folder, no AI or network dependency, safe to stop and restart.

  - One process: <home>/engine.lock (the daily run's RunLock: holder pid and process start time, a dead holder's lock is
    moved aside). A second engine on the same home refuses to start.
  - Control without sharing the ledger: commands (stop, kill, resume, enable, disable) are JSON files in
    <home>/inbox/control/; the running engine applies them between events and moves each to done/ with its result. When no
    engine runs, the command line applies them itself under the same lock.
  - Health: <home>/engine_status.json is rewritten (atomically) every heartbeat: pid, mode, last event, counts, health.
  - Logs: <home>/logs/engine.log.
  - Shutdown: a stop command, Ctrl+C, or SIGTERM/SIGBREAK finish the current event, record engine_stopped and release the
    lock. An unexpected termination leaves the lock to a dead pid (taken over next start) and a ledger that replays
    exactly; the next start reconciles (Engine.recover).
"""

import datetime as _dt
import json
import logging
import os
import signal
import time
from pathlib import Path

from .. import calendar as cal
from ..data.atomic import publish_text
from ..live import runtime as RT
from ..paper.broker import LedgerUnavailable
from .engine import Engine, SimClock, WallClock, load_config
from .events import SpoolSource

log = logging.getLogger("india_quant.engine")


def setup_logging(home, also_console=True):
    Path(home, "logs").mkdir(parents=True, exist_ok=True)
    root = logging.getLogger("india_quant.engine")
    root.setLevel(logging.INFO)
    for h in list(root.handlers):
        root.removeHandler(h)
    fh = logging.FileHandler(Path(home, "logs", "engine.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    root.addHandler(fh)
    if also_console:
        sh = logging.StreamHandler()
        sh.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
        root.addHandler(sh)
    return root


def lock_holder(home):
    """-> the live holder's lock record, or None when no engine runs on this home."""
    p = Path(home) / "engine.lock"
    if not p.exists():
        return None
    try:
        info = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    alive = RT._process_started(info.get("pid", -1)) if info.get("pid") else None
    if alive is None or (info.get("started") not in (None, alive) and alive != -1):
        return None
    return info


def control_dir(home):
    d = Path(home) / "inbox" / "control"
    (d / "done").mkdir(parents=True, exist_ok=True)
    return d


def send_control(home, cmd, **args):
    """Queue a command for the running engine. -> the file written."""
    d = control_dir(home)
    name = "%s-%s.json" % (_dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f"), cmd)
    publish_text(d / name, json.dumps(dict(args, cmd=cmd)))
    return d / name


def apply_control(engine, doc, now=None):
    """-> (result text, stop requested)."""
    cmd = doc.get("cmd")
    reason = doc.get("reason") or "by command (%s)" % cmd
    if cmd == "stop":
        return "stopping", True
    if cmd == "kill":
        engine.kill(reason, now)
        return "kill switch engaged: %s" % reason, False
    if cmd == "resume":
        problems = engine.resume(reason, now)
        return ("kill switch released" if not problems else "not resumed: %s" % "; ".join(problems)), False
    if cmd == "disable":
        engine.disable_strategy(doc["strategy"], reason, now)
        return "strategy %s disabled" % doc["strategy"], False
    if cmd == "retry-exit":
        problems = engine.exits.reset_retry(doc["position"], reason, now or engine.clock.now(), doc.get("condition"))
        return ("exit retry budget reset for %s" % doc["position"] if not problems else "not reset: %s" % "; ".join(problems)), False
    if cmd == "enable":
        engine.enable_strategy(doc["strategy"], reason, now)
        return "strategy %s enabled" % doc["strategy"], False
    return "unknown command %r" % cmd, False


class Service:
    def __init__(self, home, cfg=None, mode="spool", clock=None, engine_kwargs=None):
        self.home = Path(home)
        self.cfg = cfg or load_config()
        self.mode = mode
        self.clock = clock or (WallClock() if mode == "spool" else SimClock())
        self.engine_kwargs = engine_kwargs or {}
        self.stop_requested = None
        self.lock = RT.RunLock(self.home / "engine.lock")
        self.engine = None
        self.started = None
        self.last_event = None
        self.health = "starting"

    def _on_signal(self, signum, frame):
        self.stop_requested = "signal %s" % signum

    def _signals(self):
        for name in ("SIGINT", "SIGTERM", "SIGBREAK"):
            if hasattr(signal, name):
                try:
                    signal.signal(getattr(signal, name), self._on_signal)
                except ValueError:                  # not the main thread (tests): the stop command still works
                    pass

    def heartbeat(self, state=None):
        e = self.engine
        doc = {"pid": os.getpid(), "mode": self.mode, "state": state or self.health, "started": self.started,
               "heartbeat_at": _dt.datetime.now(cal.ist()).isoformat(), "engine_clock": e.clock.now().isoformat() if e else None,
               "last_event": self.last_event, "stats": dict(e.stats) if e else {}, "ledger_events": e.broker.ledger.seq if e else None,
               "kill_switch": e.broker.state.kill_reason if e else None, "halted": e.broker.halted if e else None}
        publish_text(self.home / "engine_status.json", json.dumps(doc, indent=1, default=str))

    def _controls(self):
        d = control_dir(self.home)
        for p in sorted(d.glob("*.json")):
            try:
                doc = json.loads(p.read_text(encoding="utf-8"))
                result, stop = apply_control(self.engine, doc, self.clock.now())
            except Exception as err:                  # a bad command is reported, never fatal
                result, stop = "failed: %s: %s" % (type(err).__name__, err), False
            log.info("control %s: %s", p.name, result)
            publish_text(d / "done" / p.name, json.dumps({"command": p.name, "result": result,
                                                          "at": _dt.datetime.now(cal.ist()).isoformat()}))
            p.unlink()
            if stop:
                self.stop_requested = "stop command"

    def _open(self):
        self.lock.acquire()                          # raises RT.LockHeld when another engine runs here
        self.started = _dt.datetime.now(cal.ist()).isoformat()
        self.engine = Engine(self.home, self.cfg, self.clock, **self.engine_kwargs)
        rec = self.engine.start(self.mode, self.clock.now())
        log.info("engine started (pid %d, mode %s); recovery: %s", os.getpid(), self.mode, rec)
        self.health = "running" if not rec["reconcile_problems"] else "degraded: reconciliation problems"
        self.heartbeat()
        return rec

    def _close(self, reason):
        try:
            if self.engine is not None and not self.engine.broker.halted:
                self.engine.stop(reason, self.clock.now())
        finally:
            self.health = "stopped: %s" % reason
            if self.engine is not None:
                self.heartbeat()
            self.lock.release()
            log.info("engine stopped: %s", reason)

    def _one(self, ev):
        r = self.engine.process(ev)
        self.last_event = {"id": ev.event_id, "ts": ev.ts.isoformat(), "accepted": r.get("accepted"), "reason": r.get("reason")}
        return r

    def run_events(self, events):
        """Process an iterable of events (a replay or a controlled list), honouring control commands between them."""
        self._signals()
        self._open()
        reason = "end of events"
        out = []
        try:
            for ev in events:
                self._controls()
                if self.stop_requested:
                    reason = self.stop_requested
                    break
                out.append(self._one(ev))
            self._controls()
        except LedgerUnavailable as err:
            reason = "halted: %s" % err
            log.error(reason)
        finally:
            self._close(reason)
        return out

    def write_monitor(self):
        from .sessions import monitor
        publish_text(self.home / "monitor.json", json.dumps(monitor(self.engine, data_root=getattr(self, "data_root", None)),
                                                            indent=1, default=str))

    def run_forward(self, data_root, poll_seconds=None, once=False, through=None):
        """The forward paper service: process every eligible new NSE session (sessions.ForwardRuntime), then wait for the next.
        Event time is the session's own (SimClock): EOD prints are never judged against the wall clock."""
        from .sessions import ForwardRuntime
        self._signals()
        self._open()
        shadow = None
        if self.cfg.get("shadow", {}).get("enabled"):
            from .shadow import ShadowEvaluator
            shadow = ShadowEvaluator(self.home, data_root, self.cfg, self.engine.status_fn)
        self.shadow = shadow
        self.data_root = data_root
        rt = ForwardRuntime(self.engine, data_root, shadow)
        poll = poll_seconds or self.cfg["forward"]["poll_seconds"]
        reason, done = "stopped", []
        beat_every = self.cfg["service"]["heartbeat_seconds"]

        def progress(report):
            self.last_event = {"session": report["session"], "skipped": report.get("skipped", False)}
            self.heartbeat()
            self._controls()
            return not self.stop_requested

        try:
            while True:
                self._controls()
                if self.stop_requested:
                    reason = self.stop_requested
                    break
                reports, notes = rt.run_pending(through, on_report=progress)
                done += reports
                if notes:
                    log.info("forward: %s", "; ".join(notes))
                self.heartbeat()
                self.write_monitor()
                if self.stop_requested:
                    reason = self.stop_requested
                    break
                if once:
                    reason = "sessions processed"
                    break
                t0 = last_beat = time.monotonic()
                while time.monotonic() - t0 < poll and not self.stop_requested:
                    self._controls()
                    now = time.monotonic()
                    if now - last_beat >= beat_every:
                        self.heartbeat()
                        last_beat = now
                    time.sleep(min(1.0, poll))
        except LedgerUnavailable as err:
            reason = "halted: %s" % err
            log.error(reason)
        except Exception as err:
            reason = "failed: %s: %s" % (type(err).__name__, err)
            log.exception("forward runtime failed")
            try:
                self.engine._error(self.clock.now(), "forward runtime", err)
            except Exception:
                pass
        finally:
            try:
                self.write_monitor()
            except Exception:
                pass
            if shadow is not None:
                shadow.close()
            self._close(reason)
        return reason, done

    def run_spool(self, max_seconds=None, idle_exit=None):
        """The long-running service: polls <home>/inbox/events and control until stopped."""
        self._signals()
        self._open()
        spool = SpoolSource(self.home)
        poll = self.cfg["service"]["poll_seconds"]
        beat_every = self.cfg["service"]["heartbeat_seconds"]
        t0 = last_beat = last_seen = time.time()
        reason = "stopped"
        failures = 0
        try:
            while True:
                self._controls()
                if self.stop_requested:
                    reason = self.stop_requested
                    break
                for what, name, item in spool.poll():
                    if what == "bad":
                        self.engine._error(self.clock.now(), "event file %s" % name, ValueError(item))
                        continue
                    try:
                        self._one(item)
                        failures = 0
                    except LedgerUnavailable:
                        raise
                    except Exception as err:          # one bad event never stops the service; repeated ones do
                        failures += 1
                        self.engine._error(self.clock.now(), "event %s" % name, err)
                        if failures >= 10:
                            raise
                    last_seen = time.time()
                if time.time() - last_beat >= beat_every:
                    self.heartbeat()
                    last_beat = time.time()
                if max_seconds is not None and time.time() - t0 > max_seconds:
                    reason = "time limit"
                    break
                if idle_exit is not None and time.time() - last_seen > idle_exit:
                    reason = "idle"
                    break
                time.sleep(poll)
        except LedgerUnavailable as err:
            reason = "halted: %s" % err
            log.error(reason)
        except Exception as err:
            reason = "failed: %s: %s" % (type(err).__name__, err)
            log.exception("engine failed")
        finally:
            self._close(reason)
        return reason
