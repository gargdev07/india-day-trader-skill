"""Data-quality checks on normalised NSE rows, and corporate-action detection.

Row checks never drop data: each row gets a list of flags; a row with an
"error" flag is excluded from processed datasets, and every flag is counted
in the quality report.
"""

import datetime as _dt

EPS = 1e-9
VERSION = "quality-2"   # part of the validated layer's cache key: a rule change rebuilds every day

ERROR_FLAGS = {"bad_date", "duplicate", "non_positive_price", "high_below_low", "open_outside_range",
               "close_outside_range", "negative_volume", "expired_contract", "missing_strike"}


def check_cash(rows, file_date):
    """Flag each cash row in place. -> {flag: count}."""
    counts, seen = {}, set()
    for r in rows:
        fl = []
        if r["date"] != file_date:
            fl.append("bad_date")
        k = (r["symbol"], r["series"])
        if k in seen:
            fl.append("duplicate")
        seen.add(k)
        ohlc = _ohlc_flags(r)
        if r["series"] == "T0" and ohlc == ["close_outside_range"]:
            # NSE's T+0 settlement series (from 2024-03-28) trades a few shares; its close is the
            # regular market's, not a T0 trade, so it can sit outside the T0 range
            ohlc = ["t0_close_is_reference"]
        fl += ohlc
        if r["volume"] is not None and r["volume"] < 0:
            fl.append("negative_volume")
        if r["volume"] == 0 and r["close"] is not None and r["prev_close"] and abs(r["close"] - r["prev_close"]) > EPS:
            fl.append("price_change_without_volume")
        r["flags"] = fl
        for f in fl:
            counts[f] = counts.get(f, 0) + 1
    return counts


def check_fo(rows, file_date):
    counts, seen = {}, set()
    for r in rows:
        fl = []
        if r["date"] != file_date:
            fl.append("bad_date")
        k = (r["instrument"], r["symbol"], r["expiry"], r["strike"], r["option_type"])
        if k in seen:
            fl.append("duplicate")
        seen.add(k)
        if r["expiry"] < r["date"]:
            fl.append("expired_contract")
        if r["instrument"].startswith("OPT") and r["strike"] is None:
            fl.append("missing_strike")
        if r["contracts"]:          # untraded contracts carry zero OHLC; only traded ones are checked
            ohlc = _ohlc_flags(r)
            if r["instrument"].startswith("FUT") and "close_outside_range" in ohlc and                     "non_positive_price" not in ohlc:
                # NSE's futures close is not the last trade (a reference / settlement-style price for thin
                # contracts), so it can fall outside the traded range: a property, not an error
                ohlc = [f if f != "close_outside_range" else "close_outside_traded_range" for f in ohlc]
            fl += ohlc
        if r["lot"] is None:
            fl.append("lot_unavailable")
        r["flags"] = fl
        for f in fl:
            counts[f] = counts.get(f, 0) + 1
    return counts


def _ohlc_flags(r):
    o, h, l, c = r["open"], r["high"], r["low"], r["close"]
    if None in (o, h, l, c):
        return ["missing_ohlc"]
    fl = []
    if min(o, h, l, c) <= 0:
        fl.append("non_positive_price")
    if h + EPS < l:
        fl.append("high_below_low")
    if not (l - EPS <= o <= h + EPS):
        fl.append("open_outside_range")
    if not (l - EPS <= c <= h + EPS):
        fl.append("close_outside_range")
    return fl


def is_valid(r):
    return not (set(r.get("flags") or ()) & ERROR_FLAGS)


# Down moves under 0.78 catch 1:2 and 1:3 bonuses (x0.667, x0.75), which a 0.6 band missed (OIL 2018-03-27).
# The price of the wider band: an unconfirmed real fall of 22 % or more is also marked suspect; research
# reports how many trades that removes and what they would have made.
CANDIDATE_LOW, CANDIDATE_HIGH = 0.78, 1.0 / 0.6


def split_candidates(series_by_symbol):
    """series_by_symbol = {symbol: [(date, close, isin), ...] sorted}, the close in whatever series traded.

    NSE's bhavcopies do NOT adjust the previous close on split / bonus ex-dates (checked on
    NESTLEIND 2024-01-05 legacy and BAJFINANCE 2025-06-16 UDiFF: both report the unadjusted close).
    So a candidate is a day where the ISIN changed (a face-value split changes it) or the close moved
    by a factor under 0.78 or over 1/0.6 from the last close. -> [{symbol, date, ratio, last_close,
    close, isin_changed}]. Candidates are evidence to confirm, not adjustments.
    """
    out = []
    for sym, rows in series_by_symbol.items():
        prev = None
        for d, close, isin in rows:
            if prev and close and prev[1]:
                ratio = close / prev[1]
                isin_changed = bool(isin and prev[2] and isin != prev[2])
                if isin_changed or ratio < CANDIDATE_LOW or ratio > CANDIDATE_HIGH:
                    out.append({"symbol": sym, "date": d, "ratio": ratio, "last_close": prev[1], "close": close,
                                "isin_changed": isin_changed})
            if close:
                prev = (d, close, isin)
    return out


def _combined(splits):
    """A split and a bonus on the same day appear as two events: also try their product."""
    out = list(splits)
    for a in range(len(splits)):
        for b in range(a + 1, len(splits)):
            (d1, f1), (d2, f2) = splits[a], splits[b]
            if abs((d1 - d2).days) <= 1:
                out.append((max(d1, d2), f1 * f2))
    return out


def confirm(candidates, splits_by_symbol, tolerance=0.25, *, exchange_actions=None):
    """Match candidates with a second source's split list ({symbol: [(date, factor)]}, factor =
    new price / old, e.g. 0.1 for 10:1; same-day events are also tried combined). A match needs the
    date within one calendar day and NSE's price ratio within `tolerance` of the factor (ex-dates of
    volatile stocks move up to a 20 % band on top of the factor). -> (events, unconfirmed).

    events: kind "split_bonus" (adjusted with the second source's exact factor), "isin_change_after_event"
    (NSE's later switch to the new ISIN) or "isin_change_no_price_effect" (an ISIN change with a
    continuous price: recorded, nothing to adjust). unconfirmed: unexplained price jumps, never
    adjusted; processed data marks them suspect."""
    exchange_actions = exchange_actions or {}
    events, pending = [], []
    for c in candidates:
        official = exchange_actions.get((c["symbol"], c["date"]))
        if official is not None:
            factor, source_url = official
            if abs(c["ratio"] / factor - 1) > tolerance:
                raise ValueError("NSE cash adjustment conflicts with observed prices: %s on %s" % (c["symbol"], c["date"]))
            events.append(dict(c, factor=factor, kind="split_bonus", confirmed_by=source_url))
            continue
        hit = None
        for d, f in _combined(splits_by_symbol.get(c["symbol"], [])):
            if abs((d - c["date"]).days) <= 1 and abs(c["ratio"] / f - 1) <= tolerance:
                hit = f
        if hit:
            events.append(dict(c, factor=hit, kind="split_bonus", confirmed_by="yahoo splits"))
        else:
            pending.append(c)
    ev_dates = {}
    for e in events:
        ev_dates.setdefault(e["symbol"], []).append(e["date"])
    unconfirmed = []
    for u in pending:
        jump = not (CANDIDATE_LOW < u["ratio"] < CANDIDATE_HIGH)
        if u["isin_changed"] and not jump:
            after = any(0 < (u["date"] - d).days <= 4 for d in ev_dates.get(u["symbol"], []))
            events.append(dict(u, factor=1.0, kind="isin_change_after_event" if after else "isin_change_no_price_effect",
                               confirmed_by="the confirmed event" if after else "continuous price"))
        else:
            unconfirmed.append(dict(u, kind="unconfirmed"))
    return events, unconfirmed


def adjustment_factors(rows, events):
    """Back-adjustment: the factor to multiply a symbol's prices on each date by, so that the series
    is continuous through every event. rows = [(date, ...)] sorted; events for that symbol."""
    evs = sorted(events, key=lambda e: e["date"])
    out, k, cum = {}, len(evs) - 1, 1.0
    for d in sorted({r[0] for r in rows}, reverse=True):
        while k >= 0 and evs[k]["date"] > d:
            cum *= evs[k]["factor"]
            k -= 1
        out[d] = cum
    return out
