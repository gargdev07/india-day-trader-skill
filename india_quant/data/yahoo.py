"""Yahoo Finance split events: the second source that confirms split / bonus candidates.

Unofficial and not authoritative on its own: a split is adjusted only when NSE's
own prices show the same ratio on the same day (quality.confirm). Responses are
kept in the raw store (provider "yahoo", dataset "splits").

Every request ends in exactly one of these, and only the first four are answers:

    splits              a valid response listing split events
    no_splits           a valid response with price history and no split event
    no_coverage         a valid response with no price history in the period (Yahoo has the symbol, not the days)
    unknown_symbol      HTTP 404: Yahoo has no such symbol

    rate_limited (429), refused (403 / 401), bad_request (400), unavailable (network, 5xx), http_error (any other HTTP
    status) and malformed (a 200 that is not a valid chart response): the source did not answer.

HTTP 400 is never read as an unknown symbol: nothing on record (fixtures, stored answers, tests) shows a 400 body that
reliably tells an invalid symbol from a bad request, so a 400 stays unresolved. Its body, when the fetcher kept one,
goes to the diagnostics so a real signature can be studied before any rule is added. These are never stored as an
    answer, never read as "no splits", and are written to <root>/diagnostics/yahoo_splits_failures.jsonl instead.

Only answers are cached in the raw store. A stored answer is reused when it runs through the date needed; a stored
"not published" marker counts as an answer only if it records the HTTP status that made it one (404), so a
marker written by an older version of this code (which also stored 403 and 429 that way) is asked again.
"""

import datetime as _dt
import json
import re
import urllib.parse
from pathlib import Path

from .store import STATUS_NOT_PUBLISHED, STATUS_OK

URL = "https://query2.finance.yahoo.com/v8/finance/chart/%s?period1=%d&period2=%d&interval=1d&events=split"
IST = _dt.timezone(_dt.timedelta(hours=5, minutes=30))
ANSWERS = ("splits", "no_splits", "no_coverage", "unknown_symbol")
UNKNOWN_SYMBOL_HTTP = (404,)
STOP_KINDS = ("rate_limited", "refused")       # stop asking for the rest of the run


class YahooUnresolved(RuntimeError):
    """The split source gave no answer for a symbol. kind: rate_limited, refused, bad_request, unavailable, http_error,
    malformed, not_requested."""

    def __init__(self, symbol, kind, detail, http_status=None, url=None):
        super().__init__("%s: %s (%s)" % (symbol, kind, detail))
        self.symbol, self.kind, self.detail, self.http_status, self.url = symbol, kind, detail, http_status, url


class MalformedAnswer(ValueError):
    pass


def _key(symbol, start, end):
    return "%s_%s_%s.json" % (symbol.replace("&", "_"), start.isoformat(), end.isoformat())


def stored_index(store):
    """{(symbol key, start): [(end, key)]} of every stored split response, plus "_meta": {key: record}, read in one pass."""
    metas = store.latest_metas("yahoo", "splits")
    out = {"_meta": metas}
    for k in metas:
        try:
            sym, s, e = k[:-5].rsplit("_", 2)
            out.setdefault((sym, s), []).append((_dt.date.fromisoformat(e), k))
        except ValueError:
            continue
    return out


def validate(data, symbol=None):
    """A 200 body -> (kind, [(date, factor)]) with kind splits / no_splits / no_coverage, or raise MalformedAnswer."""
    try:
        doc = json.loads(data.decode("utf-8"))
        chart = doc["chart"]
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        raise MalformedAnswer("not a chart response: %s" % e)
    if not isinstance(chart, dict):
        raise MalformedAnswer("chart is not an object")
    if chart.get("error"):
        raise MalformedAnswer("chart error: %s" % (chart["error"],))
    res = chart.get("result")
    if not isinstance(res, list) or not res or not isinstance(res[0], dict) or not isinstance(res[0].get("meta"), dict):
        raise MalformedAnswer("no result with meta")
    res = res[0]
    got = str(res["meta"].get("symbol") or "")
    if symbol is not None and got and got.upper() != (symbol + ".NS").upper():
        raise MalformedAnswer("answer is for %s, not %s.NS" % (got, symbol))
    events = res.get("events") or {}
    if not isinstance(events, dict):
        raise MalformedAnswer("events is not an object")
    raw = events.get("splits") or {}
    if not isinstance(raw, dict):
        raise MalformedAnswer("splits is not an object")
    out = []
    for ev in raw.values():
        try:
            num, den = float(ev["numerator"]), float(ev["denominator"])
            d = _dt.datetime.fromtimestamp(int(ev["date"]), IST).date()
        except (KeyError, TypeError, ValueError) as e:
            raise MalformedAnswer("bad split event %r: %s" % (ev, e))
        if num <= 0 or den <= 0:
            raise MalformedAnswer("bad split ratio %r" % (ev,))
        out.append((d, den / num))
    if out:
        return "splits", sorted(out)
    return ("no_splits" if res.get("timestamp") else "no_coverage"), []


def parse(data):
    """Lenient: the split events of a body, [] if it cannot be read. Answers are judged with validate()."""
    try:
        return validate(data)[1]
    except MalformedAnswer:
        return []


def _stored_answer(store, m, symbol):
    """A stored record -> (kind, splits), or None when it is not an answer (a failure stored by older code, a body that
    no longer validates)."""
    if m is None:
        return None
    if m["status"] == STATUS_NOT_PUBLISHED:
        return ("unknown_symbol", []) if m.get("http_status") in UNKNOWN_SYMBOL_HTTP else None
    try:
        return validate(store.read("yahoo", "splits", m["key"], meta=m), symbol)
    except MalformedAnswer:
        return None


def _http_status(e):
    code = getattr(e, "http_status", None)
    if code is None:
        hit = re.search(r"HTTP (\d{3})", str(e))
        code = int(hit.group(1)) if hit else None
    return code


def classify_failure(e):
    code = _http_status(e)
    if code is None or code >= 500:
        return "unavailable", code
    if code == 429:
        return "rate_limited", code
    if code in (401, 403):
        return "refused", code
    if code == 400:
        return "bad_request", code
    if code in UNKNOWN_SYMBOL_HTTP:
        return "unknown_symbol", code
    return "http_error", code


def record_failure(store, err):
    """Diagnostics for a request that got no answer, kept apart from the raw store's answers."""
    p = Path(store.root).parent / "diagnostics" / "yahoo_splits_failures.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"at": _dt.datetime.now(_dt.timezone.utc).isoformat(), "symbol": err.symbol, "kind": err.kind,
                             "http_status": err.http_status, "detail": str(err.detail)[:300], "url": err.url}) + "\n")


def answer(store, fetcher, symbol, start, end, need_through=None, index=None):
    """-> {"kind": one of ANSWERS, "splits": [(date, factor)], "from": "cache" | "yahoo", "key"}, or raise YahooUnresolved.

    With need_through (and the stored_index), the newest stored answer for the same start that runs through
    need_through is reused: a split on or before its end is in it. Otherwise only the exact (start, end) answer is.
    fetcher None: answer from the store only (not_requested when it has none)."""
    sk = symbol.replace("&", "_")
    key = _key(symbol, start, end)
    if index is not None:
        metas = index["_meta"]
        if need_through is not None:
            options = sorted((x for x in index.get((sk, start.isoformat()), []) if x[0] >= need_through), reverse=True)
        else:
            options = [(end, key)] if key in metas else []
        for _, k in options:
            got = _stored_answer(store, metas.get(k), symbol)
            if got is not None:
                return {"kind": got[0], "splits": got[1], "from": "cache", "key": k}
    else:
        got = _stored_answer(store, store.meta("yahoo", "splits", key), symbol)
        if got is not None:
            return {"kind": got[0], "splits": got[1], "from": "cache", "key": key}
    p1 = int(_dt.datetime.combine(start, _dt.time(), IST).timestamp())
    p2 = int(_dt.datetime.combine(end + _dt.timedelta(days=1), _dt.time(), IST).timestamp())
    url = URL % (urllib.parse.quote(symbol + ".NS", safe=".-"), p1, p2)
    if fetcher is None:
        raise YahooUnresolved(symbol, "not_requested", "no stored answer covers %s and requests are stopped" % need_through, url=url)
    try:
        status, data = fetcher.get(url)
    except Exception as e:
        kind, code = classify_failure(e)
        if kind != "unknown_symbol":
            body = (getattr(e, "body", b"") or b"")[:300].decode("utf-8", "replace")
            err = YahooUnresolved(symbol, kind, "%s: %s%s" % (type(e).__name__, e, " | body: %s" % body if body else ""), code, url)
            record_failure(store, err)
            raise err
        status, data = code, b""
    if status in UNKNOWN_SYMBOL_HTTP:
        store.put("yahoo", "splits", key, b"", url, STATUS_NOT_PUBLISHED, extra={"http_status": status})
        return {"kind": "unknown_symbol", "splits": [], "from": "yahoo", "key": key}
    if status != 200:
        err = YahooUnresolved(symbol, classify_failure(RuntimeError("HTTP %d" % status))[0], "HTTP %d" % status, status, url)
        record_failure(store, err)
        raise err
    try:
        kind, splits = validate(data, symbol)
    except MalformedAnswer as e:
        err = YahooUnresolved(symbol, "malformed", str(e), 200, url)
        record_failure(store, err)
        raise err
    store.put("yahoo", "splits", key, data, url, STATUS_OK)
    return {"kind": kind, "splits": splits, "from": "yahoo", "key": key}


def splits(store, fetcher, symbol, start, end, need_through=None, index=None):
    """-> [(date, factor)] for an NSE symbol, factor = new price / old (0.1 for a 10:1 split). Raises YahooUnresolved
    when the source gave no answer: that is never read as "no splits"."""
    return answer(store, fetcher, symbol, start, end, need_through, index)["splits"]
