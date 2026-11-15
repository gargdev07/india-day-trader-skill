"""Kotak Neo market-data socket client (native_batch). Market data only.

Lifecycle (docs/market-data-apis/websocket.md): open the socket, send the auth message first, wait for 1117 (or 1119)
with the per-exchange dividers, then subscribe. "The server does not remember subscriptions across connections": after
any drop this client re-opens, re-authenticates, re-reads the dividers and re-sends every subscription, and each step
is a FeedStatus the recorder journals. No application ping exists in this protocol; the WebSocket layer's ping
(ping_interval / ping_timeout) detects a dead connection. A stretch with no frame at all is reported as SILENT (a quiet
market and a stalled feed look the same from here; the report shows which).

An auth failure (1120), or a session that is no longer valid, stops the client: only a new login (a fresh TOTP) can
fix it, and retrying a refused session is not useful. Any other failure is retried with back-off until stop.
"""

import asyncio
import json
import logging
import time

from .. import feed as F
from . import protocol as P

log = logging.getLogger("india_quant.broker.kotak.feed")


class SubscriptionLimit(ValueError):
    pass


class AuthFailed(RuntimeError):
    pass


def _default_connector(url, **kw):
    from websockets.asyncio.client import connect
    return connect(url, **kw)


class KotakFeed(F.MarketDataProvider):
    def __init__(self, session, on_entry, connector=None, backoff=(1, 2, 5, 10, 30, 60), ping_interval=20.0, ping_timeout=20.0,
                 auth_timeout=15.0, silence_seconds=30.0, batch=200, clock_ns=time.time_ns, sleep=asyncio.sleep):
        """on_entry(kind, recv_ns, data): every frame received, control message sent and status, in order (the journal).
        kind is one of journal.BINARY / TEXT / SENT / STATUS."""
        self.session = session
        self.on_entry = on_entry
        self.connector = connector or _default_connector
        self.backoff = backoff
        self.ping_interval, self.ping_timeout = ping_interval, ping_timeout
        self.auth_timeout = auth_timeout
        self.silence_seconds = silence_seconds
        self.batch = batch
        self.clock_ns = clock_ns
        self.sleep = sleep
        self.wanted = {}                        # (key, mode) -> InstrumentRef: what must be subscribed on every connection
        self.dividers = {}
        self.symbols = {}                       # "segment|token" -> trading symbol (from acks)
        self.conn = None
        self.connected = False
        self.attempt = 0
        self.reconnects = 0
        self.stopped = None

    # ---------------------------------------------------------------- journal helpers

    def _status(self, state, detail="", attempt=0):
        s = F.FeedStatus(state, self.clock_ns(), detail, attempt)
        log.info("feed %s%s", state, (": " + detail) if detail else "")
        self.on_entry("s", s.recv_ns, s.to_dict())
        return s

    async def _send(self, text):
        await self.conn.send(text)
        self.on_entry("x", self.clock_ns(), text)

    # ---------------------------------------------------------------- subscriptions

    def _check_limit(self, instruments, mode):
        new = {(i.key, mode) for i in instruments} - set(self.wanted)
        if len(self.wanted) + len(new) > P.MAX_SUBSCRIPTIONS:
            raise SubscriptionLimit("%d subscriptions would exceed Kotak's limit of %d" % (len(self.wanted) + len(new),
                                                                                         P.MAX_SUBSCRIPTIONS))

    async def subscribe(self, instruments, mode="scrips"):
        if mode not in P.MODES:
            raise ValueError("mode %r (one of %s)" % (mode, ", ".join(P.MODES)))
        self._check_limit(instruments, mode)
        for i in instruments:
            self.wanted[(i.key, mode)] = i
            if i.symbol:
                self.symbols.setdefault(i.key, i.symbol)
        if self.connected:
            await self._send_subscriptions([i.key for i in instruments], mode)

    async def unsubscribe(self, instruments, mode="scrips"):
        keys = [i.key for i in instruments if (i.key, mode) in self.wanted]
        for k in keys:
            del self.wanted[(k, mode)]
        if self.connected and keys:
            for chunk in range(0, len(keys), self.batch):
                await self._send(P.unsubscribe_message(mode, keys[chunk:chunk + self.batch]))

    async def snapshot(self, instruments, mode="scrips"):
        if self.connected:
            keys = [i.key for i in instruments]
            for chunk in range(0, len(keys), self.batch):
                await self._send(P.snapshot_message(mode, keys[chunk:chunk + self.batch]))

    async def _send_subscriptions(self, keys, mode):
        for chunk in range(0, len(keys), self.batch):
            await self._send(P.subscribe_message(mode, keys[chunk:chunk + self.batch]))

    async def _resubscribe_all(self):
        by_mode = {}
        for (key, mode) in self.wanted:
            by_mode.setdefault(mode, []).append(key)
        for mode, keys in sorted(by_mode.items()):
            await self._send_subscriptions(sorted(keys), mode)
        if by_mode:
            self._status(F.SUBSCRIBED, "%d instruments re-sent in %s" % (len(self.wanted), ", ".join(sorted(by_mode))))

    # ---------------------------------------------------------------- connect and authenticate

    async def connect(self):
        ucc, sid = self.session.feed_credentials()           # raises when the session is no longer valid
        self._status(F.CONNECTING, self.session.feed_url, self.attempt)
        self.conn = await self.connector(self.session.feed_url, ping_interval=self.ping_interval, ping_timeout=self.ping_timeout,
                                         max_size=2 ** 22, open_timeout=15)
        await self.conn.send(P.auth_message(ucc, sid, self.clock_ns() // 1_000_000))   # never journaled: it carries the sid
        deadline = time.monotonic() + self.auth_timeout
        while True:
            left = deadline - time.monotonic()
            if left <= 0:
                raise ConnectionError("no auth reply within %.0f s" % self.auth_timeout)
            raw = await asyncio.wait_for(self.conn.recv(), timeout=left)
            now = self.clock_ns()
            if isinstance(raw, (bytes, bytearray)):
                self.on_entry("b", now, bytes(raw))       # data before the auth reply: kept, decoded later
                continue
            msg = P.parse_text(raw)
            if msg["type"] == "auth_failed":
                self.on_entry("t", now, {"type": "auth_failed", "message": self._redact(msg.get("message", ""))})
                self.session.invalidate("feed auth failed: %s" % self._redact(msg.get("message", "")))
                raise AuthFailed(self._redact(msg.get("message") or "auth failed (1120)"))
            if msg["type"] in ("auth_ok", "auth_connect"):
                self.dividers = dict(msg["dividers"])
                self.on_entry("t", now, {"type": msg["type"], "dividers": {str(k): v for k, v in self.dividers.items()}})
                break
            self._on_text(now, msg)
        self.connected = True
        self._status(F.CONNECTED, "dividers %s" % self.dividers, self.attempt)
        await self._resubscribe_all()

    def _on_text(self, now, msg):
        if msg["type"] == "ack":
            self.symbols.update(msg["symbols"])
            self.on_entry("t", now, {"type": "ack", "error_code": msg.get("error_code"), "description": msg.get("description"),
                                     "symbols": msg["symbols"], "keys": msg.get("keys", sorted(msg["symbols"]))})
            if msg.get("error_code") not in (None, 0, "0", 200, "200") and str(msg.get("description", "")).upper() != "SUBSCRIBED":
                self._status("subscribe_refused", "%s %s" % (msg.get("error_code"), msg.get("description")))
        elif msg["type"] in ("auth_ok", "auth_connect"):
            # a second auth reply after the first (1119 then 1117): its dividers count, and it is journaled in the same
            # shape as the first (dividers only, never the server's whole document)
            if msg["dividers"]:
                self.dividers = dict(msg["dividers"])
            self.on_entry("t", now, {"type": msg["type"], "dividers": {str(k): v for k, v in self.dividers.items()}})
        else:
            # a message this client does not know: journaled for diagnosis, as text with the session's secrets blanked
            # (the server could echo the sid or a token; the journal must never hold one)
            doc = msg.get("doc", msg.get("text"))
            self.on_entry("t", now, {"type": msg["type"], "text": self._redact(json.dumps(doc, default=str))[:4000]})

    def _redact(self, text):
        r = getattr(self.session, "redact", None)
        return r(text) if r else text

    # ---------------------------------------------------------------- the loop

    async def run(self, stop):
        """Receive until stop (an asyncio.Event) is set, reconnecting as needed. -> the reason it ended."""
        silent_since = None
        while not stop.is_set():
            try:
                if not self.connected:
                    await self.connect()
                    self.attempt = 0
                    silent_since = None
                try:
                    raw = await asyncio.wait_for(self.conn.recv(), timeout=min(self.silence_seconds, 1.0))
                except (asyncio.TimeoutError, TimeoutError):
                    if silent_since is None:
                        silent_since = time.monotonic()
                    elif silent_since is not False and time.monotonic() - silent_since >= self.silence_seconds:
                        self._status(F.SILENT, "no frame for %.0f s" % (time.monotonic() - silent_since))
                        silent_since = False                  # reported once per silent stretch
                    continue
                now = self.clock_ns()
                silent_since = None
                if isinstance(raw, (bytes, bytearray)):
                    self.on_entry("b", now, bytes(raw))
                else:
                    msg = P.parse_text(raw)
                    if msg["type"] == "auth_failed":
                        self.session.invalidate("feed auth failed: %s" % self._redact(msg.get("message", "")))
                        raise AuthFailed(self._redact(msg.get("message") or "auth failed (1120)"))
                    self._on_text(now, msg)
            except AuthFailed as err:
                self._status(F.AUTH_FAILED, str(err))
                await self._drop()
                self.stopped = "auth failed: %s" % err
                return self.stopped
            except Exception as err:
                if stop.is_set():
                    break
                from .session import KotakLoginError
                if isinstance(err, KotakLoginError):
                    self._status(F.AUTH_FAILED, str(err))
                    await self._drop()
                    self.stopped = str(err)
                    return self.stopped
                was = self.connected
                await self._drop()
                self._status(F.DISCONNECTED, "%s: %s" % (type(err).__name__, err), self.attempt)
                if was:
                    self.reconnects += 1
                delay = self.backoff[min(self.attempt, len(self.backoff) - 1)]
                self.attempt += 1
                self._status(F.RECONNECTING, "in %s s" % delay, self.attempt)
                try:
                    await asyncio.wait_for(stop.wait(), timeout=delay)
                except (asyncio.TimeoutError, TimeoutError):
                    pass
        await self._drop()
        self._status(F.CLOSED, "stop requested")
        self.stopped = "stop requested"
        return self.stopped

    async def _drop(self):
        self.connected = False
        if self.conn is not None:
            try:
                await self.conn.close()
            except Exception:
                pass
        self.conn = None

    async def close(self):
        await self._drop()
