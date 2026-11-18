"""Kotak Neo historical candles: the broker's own intraday history, for backtesting the intraday strategies.

    GET https://mis.kotaksecurities.com/market-data/1.0/historical/details
        ?neosymbol=<segment>|<token or index name>&interval=<1min..W>&fromdate=YYYY-MM-DD&todate=YYYY-MM-DD
        header Authorization: <access token>       (no TOTP / MPIN session needed)

Source: Kotak's official SDK kotakneoapi 3.0.13 (github.com/Kotak-Neo/kotak-neo-python, docs/functions/market_data/
historical_data.md and neo_api_client/services/historical_data.py, read 2026-11-16). Documented facts:
  * intervals 1min 3min 5min 10min 15min 30min 60min D W; a request may span at most 30 days (1-5min), 60 (10-15min),
    90 (30-60min), 180 (D, W); no overall look-back limit is documented: `probe` measures it
  * each candle is [timestamp ISO with offset, open, high, low, close, volume, oi]; oi is not populated yet
  * the same backend rate limits as quotes(); a 429 may carry Retry-After
  * mcx_fo and nse_com have no history
  * a known defect (kotak-neo-python issue 60): 1-minute requests for weekend special sessions return no candles

Market data only: this module knows no order endpoint. The access token is typed by the person running it (hidden
prompt in __main__), lives in memory only, and is never written, logged or put in an exception message.

Store (outside the repository and outside qdata): <repo>/../market_history/kotak/<interval>/<SYMBOL>.parquet, one row per
candle, merged on re-fetch (a later fetch of the same candle replaces it), with a manifest of every request made.
"""

import datetime as _dt
import http.client
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE_URL = "https://mis.kotaksecurities.com"
PATH = "/market-data/1.0/historical/details"
MAX_DAYS = {"1min": 30, "3min": 30, "5min": 30, "10min": 60, "15min": 60, "30min": 90, "60min": 90, "D": 180, "W": 180}
REPO = Path(__file__).resolve().parents[3]
DEFAULT_HOME = REPO.parent / "market_history" / "kotak"
IST = _dt.timezone(_dt.timedelta(hours=5, minutes=30))


class HistoryError(RuntimeError):
    """A refused or failed request. The message never contains the access token."""


def chunks(start, end, interval):
    """[(from, to)] covering start..end inclusive, each within the interval's documented maximum span."""
    if interval not in MAX_DAYS:
        raise HistoryError("interval %r is not one Kotak documents (%s)" % (interval, ", ".join(MAX_DAYS)))
    span = _dt.timedelta(days=MAX_DAYS[interval] - 1)
    out, a = [], start
    while a <= end:
        b = min(a + span, end)
        out.append((a, b))
        a = b + _dt.timedelta(days=1)
    return out


def parse(body):
    """-> [{"t": aware datetime, "o", "h", "l", "c", "v"}] from a response document; HistoryError if it is not a success."""
    if not isinstance(body, dict):
        raise HistoryError("unexpected response type %s" % type(body).__name__)
    st = str(body.get("status", "")).lower()
    if st != "success":
        fault = body.get("fault") or body.get("message") or body.get("error") or "status %r" % body.get("status")
        raise HistoryError("Kotak refused the request: %s" % (fault if isinstance(fault, str) else json.dumps(fault)[:300]))
    rows = ((body.get("data") or {}).get("candles")) or []
    out = []
    for r in rows:
        if not isinstance(r, (list, tuple)) or len(r) < 6:
            continue
        ts = str(r[0])
        if len(ts) >= 5 and ts[-5] in "+-" and ts[-3] != ":":            # +0530 -> +05:30 (fromisoformat on 3.10)
            ts = ts[:-2] + ":" + ts[-2:]
        try:
            t = _dt.datetime.fromisoformat(ts)
        except ValueError:
            continue
        if t.tzinfo is None:
            t = t.replace(tzinfo=IST)
        o, h, l, c = (float(x) for x in r[1:5])
        out.append({"t": t.astimezone(IST), "o": o, "h": h, "l": l, "c": c, "v": float(r[5] or 0)})
    out.sort(key=lambda x: x["t"])
    return out


class Client:
    """GETs with the access token in memory only. opener(request) -> response, for tests."""

    def __init__(self, access_token, base_url=BASE_URL, opener=None, pause=0.35, sleep=time.sleep, retries=4):
        self._token = (access_token or "").strip()
        if not self._token:
            raise HistoryError("no access token")
        self.base_url = (base_url or BASE_URL).rstrip("/")
        self._open = opener or (lambda req: urllib.request.urlopen(req, timeout=60))
        self.pause, self.sleep, self.retries = pause, sleep, retries
        self.requests = 0

    def __repr__(self):
        return "kotak.history.Client(base_url=%s, requests=%d)" % (self.base_url, self.requests)

    def _scrub(self, text):
        return str(text).replace(self._token, "***") if self._token else str(text)

    def candles(self, neosymbol, interval, start, end):
        what = "%s %s %s..%s" % (neosymbol, interval, start, end)
        return parse(self.get_json(PATH, {"neosymbol": neosymbol, "interval": interval, "fromdate": start.isoformat(),
                                          "todate": end.isoformat()}, what, error_doc=parse))

    def get_json(self, path, params, what, error_doc=None):
        """One GET of a market-data endpoint, retried on 429 / 5xx / dropped connections. -> the JSON body.
        error_doc(body) is called on an HTTP 400 body, to raise Kotak's own error message."""
        q = urllib.parse.urlencode(params)
        req = urllib.request.Request(self.base_url + path + "?" + q, headers={
            "Authorization": self._token, "Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"})
        wait = 2.0
        for attempt in range(self.retries + 1):
            self.requests += 1
            try:
                with self._open(req) as resp:
                    body = json.loads(resp.read().decode("utf-8"))
                self.sleep(self.pause)
                return body
            except urllib.error.HTTPError as e:
                text = self._scrub(e.read()[:400].decode("utf-8", "replace") if hasattr(e, "read") else "")
                if e.code in (429, 500, 502, 503, 504) and attempt < self.retries:
                    ra = e.headers.get("Retry-After") if getattr(e, "headers", None) else None
                    self.sleep(float(ra) if ra and str(ra).isdigit() else wait)
                    wait *= 2
                    continue
                if e.code == 400 and error_doc is not None:
                    try:
                        body = json.loads(text)
                        error_doc(body)                     # Kotak's own ERROR document, raised as a HistoryError
                        return body
                    except (ValueError, HistoryError) as inner:
                        raise HistoryError("HTTP 400 for %s: %s" % (what, self._scrub(inner))) from None
                raise HistoryError("HTTP %s for %s: %s" % (e.code, what, text)) from None
            except (urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError) as e:
                # a dropped connection (seen live 16 Nov: RemoteDisconnected after ~450 requests) is retried with backoff
                if attempt < self.retries:
                    self.sleep(wait)
                    wait *= 2
                    continue
                raise HistoryError("network error: %s" % self._scrub(getattr(e, "reason", e))) from None
        raise HistoryError("no response")


# ---------------------------------------------------------------- store

def _path(home, interval, symbol):
    return Path(home) / interval / ("%s.parquet" % symbol.replace("|", "_").replace(" ", "_").upper())


def read(home, interval, symbol):
    """-> [candle dicts] stored for the symbol, in time order ([] when none)."""
    p = _path(home, interval, symbol)
    if not p.exists():
        return []
    import pyarrow.parquet as pq
    t = pq.read_table(p).to_pylist()
    return [{"t": r["t"].astimezone(IST), "o": r["o"], "h": r["h"], "l": r["l"], "c": r["c"], "v": r["v"]} for r in t]


def write(home, interval, symbol, candles):
    """Merge `candles` into the stored ones (a re-fetched candle replaces the stored one). -> rows stored."""
    import pyarrow as pa
    from ...data.atomic import publish_parquet
    merged = {c["t"]: c for c in read(home, interval, symbol)}
    merged.update({c["t"]: c for c in candles})
    rows = [merged[k] for k in sorted(merged)]
    p = _path(home, interval, symbol)
    p.parent.mkdir(parents=True, exist_ok=True)
    t = pa.Table.from_pylist(rows, schema=pa.schema([("t", pa.timestamp("us", tz="Asia/Kolkata")), ("o", pa.float64()),
                                                     ("h", pa.float64()), ("l", pa.float64()), ("c", pa.float64()),
                                                     ("v", pa.float64())]))
    publish_parquet(t.replace_schema_metadata({"source": "Kotak Neo market-data/1.0/historical/details",
                                               "interval": interval, "symbol": symbol}), p)
    return len(rows)


def _log(home, doc):
    p = Path(home) / "requests.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(doc, default=str) + "\n")


def stored_range(home, interval, symbol):
    """(first date, last date) stored for the symbol, or None."""
    rows = read(home, interval, symbol)
    return (rows[0]["t"].date(), rows[-1]["t"].date()) if rows else None


def fetch(client, home, symbol, neosymbol, interval, start, end, log=print, resume=True):
    """Every chunk of start..end for one instrument into the store. -> {"candles", "days", "chunks", "errors"}.
    resume: a symbol whose stored candles already reach `end` (within 4 days) from at most 10 days after `start` is
    skipped, so a rerun after an interruption continues where it stopped."""
    if resume:
        r = stored_range(home, interval, symbol)
        if r and r[0] <= start + _dt.timedelta(days=10) and r[1] >= end - _dt.timedelta(days=4):
            log("%-12s %s already stored %s..%s: skipped" % (symbol, interval, r[0], r[1]))
            return {"candles": 0, "days": 0, "chunks": 0, "errors": [], "skipped": True}
    got, errors = [], []
    for a, b in chunks(start, end, interval):
        try:
            rows = client.candles(neosymbol, interval, a, b)
            got.extend(rows)
            _log(home, {"at": _dt.datetime.now(IST).isoformat(), "symbol": symbol, "neosymbol": neosymbol,
                        "interval": interval, "from": a, "to": b, "candles": len(rows)})
        except HistoryError as e:
            errors.append("%s..%s: %s" % (a, b, e))
            _log(home, {"at": _dt.datetime.now(IST).isoformat(), "symbol": symbol, "interval": interval, "from": a,
                        "to": b, "error": str(e)})
    if got:
        write(home, interval, symbol, got)
    days = len({c["t"].date() for c in got})
    log("%-12s %s %s..%s: %d candles on %d days%s" % (symbol, interval, start, end, len(got), days,
                                                      ("; %d chunk errors" % len(errors)) if errors else ""))
    return {"candles": len(got), "days": days, "chunks": len(chunks(start, end, interval)), "errors": errors}


def probe(client, neosymbol, interval="5min", today=None, back_years=12):
    """How far back Kotak serves this interval: a window a year further back each step until one is empty, then month
    by month back from the earliest year that had data. -> {"earliest_window_with_data", "windows": [(from, to, n)]}."""
    today = today or _dt.date.today()
    span = _dt.timedelta(days=MAX_DAYS[interval] - 1)
    out = []

    def n_at(end):
        try:
            n = len(client.candles(neosymbol, interval, end - span, end))
        except HistoryError as e:
            n = "error: %s" % e
        out.append((end - span, end, n))
        return n if isinstance(n, int) else 0

    earliest = None
    for y in range(back_years + 1):
        end = today - _dt.timedelta(days=365 * y)
        if n_at(end):
            earliest = end - span
        elif y > 0:
            break
    if earliest is not None:
        end = earliest + span
        for _ in range(12):
            end = end - _dt.timedelta(days=30)
            if not n_at(end):
                break
            earliest = end - span
    return {"neosymbol": neosymbol, "interval": interval, "earliest_window_with_data": earliest, "windows": out}


# ---------------------------------------------------------------- the research harness's shape

def load_days(home, symbols, interval="5min", before=None, quarantine=True):
    """-> ({symbol: {date: [candle or None] * 75}}, {symbol: problem}) from the store, in the shape
    india_quant.intraday.research uses (09:15 .. 15:25 five-minute slots). Days before `before` only.
    quarantine: days that failed the bhavcopy check (quality.py, <store>/quarantine.json) are left out, and counted in
    problems["_quarantined"] as {symbol: days left out}."""
    if interval != "5min":
        raise HistoryError("the research harness runs on 5-minute candles")
    out, problems = {}, {}
    q = {}
    if quarantine:
        from .quality import load_quarantine
        q = {s: set(v) for s, v in load_quarantine(home).items()}
    left_out = {}
    for s in symbols:
        rows = read(home, interval, s)
        if not rows:
            problems[s] = "no Kotak history stored for %s (%s)" % (s, interval)
            continue
        days = {}
        for r in rows:
            d = r["t"].date()
            if before and d >= before:
                continue
            if d.isoformat() in q.get(s, ()):
                left_out.setdefault(s, set()).add(d)
                continue
            k = (r["t"].hour * 60 + r["t"].minute - (9 * 60 + 15)) // 5
            if not 0 <= k < 75:
                continue
            row = days.setdefault(d, [None] * 75)
            row[k] = {"start": r["t"], "o": r["o"], "h": r["h"], "l": r["l"], "c": r["c"], "v": r["v"] or None,
                      "quality": []}
        out[s] = days
    if left_out:
        problems["_quarantined"] = {s: len(v) for s, v in left_out.items()}
    return out, problems
