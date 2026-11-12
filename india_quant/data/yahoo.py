"""Yahoo Finance split events: the second source that confirms split / bonus candidates.

Unofficial and not authoritative on its own: a split is adjusted only when NSE's
own prices show the same ratio on the same day (quality.confirm). Responses are
kept in the raw store (provider "yahoo", dataset "splits").
"""

import datetime as _dt
import json
import urllib.parse

from .store import STATUS_NOT_PUBLISHED, STATUS_OK

URL = "https://query2.finance.yahoo.com/v8/finance/chart/%s?period1=%d&period2=%d&interval=1d&events=split"
IST = _dt.timezone(_dt.timedelta(hours=5, minutes=30))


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


def splits(store, fetcher, symbol, start, end, need_through=None, index=None):
    """-> [(date, factor)] for an NSE symbol, factor = new price / old (0.1 for a 10:1 split).

    With need_through (and the stored_index), a stored response for the same start that already runs through
    need_through is reused instead of downloading again: a split on or before its end is in it. Without it, only the
    exact (start, end) response is reused, as before."""
    key = "%s_%s_%s.json" % (symbol.replace("&", "_"), start.isoformat(), end.isoformat())
    if need_through is not None and index is not None:
        have = [x for x in index.get((symbol.replace("&", "_"), start.isoformat()), []) if x[0] >= need_through]
        if have:
            key = max(have)[1]
    m = index["_meta"].get(key) if index is not None else store.meta("yahoo", "splits", key)
    if m is None:
        p1 = int(_dt.datetime.combine(start, _dt.time(), IST).timestamp())
        p2 = int(_dt.datetime.combine(end + _dt.timedelta(days=1), _dt.time(), IST).timestamp())
        url = URL % (urllib.parse.quote(symbol + ".NS", safe=".-"), p1, p2)
        try:
            status, data = fetcher.get(url)
        except Exception as e:                       # Yahoo answers 400 for symbols it does not know
            if "HTTP 4" not in str(e):
                raise
            status, data = 404, b""
        m = store.put("yahoo", "splits", key, data, url, STATUS_OK if status == 200 else STATUS_NOT_PUBLISHED)
    if m["status"] != STATUS_OK:
        return []
    return parse(store.read("yahoo", "splits", key, meta=m))


def parse(data):
    try:
        res = (json.loads(data.decode("utf-8"))["chart"]["result"] or [{}])[0]
    except (ValueError, KeyError, TypeError, IndexError):
        return []
    out = []
    for ev in ((res.get("events") or {}).get("splits") or {}).values():
        num, den = ev.get("numerator"), ev.get("denominator")
        if num and den:
            d = _dt.datetime.fromtimestamp(int(ev["date"]), IST).date()
            out.append((d, float(den) / float(num)))
    return sorted(out)
