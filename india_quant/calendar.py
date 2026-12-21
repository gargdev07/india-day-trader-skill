"""NSE trading calendar and IST handling, from config/calendar/nse.json.

IST is a fixed UTC+05:30 offset (India has no daylight saving), so no time-zone
database is needed. A date in a year the config does not cover raises, rather
than guessing that it is a trading day.
"""

import datetime as _dt
from dataclasses import dataclass

from . import config

_CAL = None


class CalendarError(ValueError):
    pass


def _cal():
    global _CAL
    if _CAL is None:
        doc = config.load("calendar/nse.json")
        config.require(doc, ("utc_offset_minutes", "sessions", "years"), "calendar/nse.json")
        _CAL = doc
    return _CAL


def ist():
    return _dt.timezone(_dt.timedelta(minutes=_cal()["utc_offset_minutes"]), "IST")


def to_ist(t):
    """An aware datetime (any zone) -> aware IST. Naive input is refused: say what zone it is in."""
    if t.tzinfo is None:
        raise CalendarError("naive datetime %s: attach a time zone (UTC or IST) first" % t)
    return t.astimezone(ist())


def to_utc(t):
    if t.tzinfo is None:
        raise CalendarError("naive datetime %s: attach a time zone (UTC or IST) first" % t)
    return t.astimezone(_dt.timezone.utc)


def _year(d):
    y = _cal()["years"].get(str(d.year))
    if y is None:
        raise CalendarError("no NSE holiday list for %d in config/calendar/nse.json: add NSE's circular "
                            "for that year before using it" % d.year)
    return y


def holiday_name(d):
    """The holiday's name, or None on a weekday the exchange is open. Raises for an unknown year."""
    return _year(d)["holidays"].get(d.isoformat())


def is_trading_day(d):
    if d.weekday() >= 5:
        _year(d)
        return False
    return holiday_name(d) is None


def special_session(d):
    """A special session NSE held on `d` (a weekend or holiday it opened for: Muhurat trading, a Budget day), or None.
    -> {"note", "open", "close"}: open/close ("HH:MM") only when the config lists hours from a verified source, else None.
    Only sessions listed in the config, each found in NSE's own published files. Raises for an unknown year."""
    v = (_year(d).get("special_sessions") or {}).get(d.isoformat())
    if v is None:
        return None
    if isinstance(v, str):
        return {"note": v, "open": None, "close": None}
    return {"note": v.get("note", ""), "open": v.get("open"), "close": v.get("close")}


@dataclass(frozen=True)
class Session:
    date: _dt.date
    open: _dt.datetime             # None: a special session whose hours are not verified (never assumed to be regular)
    close: _dt.datetime
    special: str = None            # a special session's note


def session(d, segment="cash"):
    """The session of `d` in IST, or None when NSE is closed. A listed special session is a session; its open and close
    are given only when the config lists verified hours, and are None otherwise: callers must not assume the regular
    window (the paper broker then accepts only orders that reduce a held position). is_trading_day and trading_days keep
    meaning regular sessions only."""
    special = None
    if not is_trading_day(d):
        special = special_session(d)
        if special is None:
            return None
    s = _cal()["sessions"].get(segment)
    if s is None:
        raise CalendarError("no session for segment %r" % segment)
    tz = ist()
    hm = lambda x: _dt.time(*map(int, x.split(":")))
    if special is not None:
        if not (special["open"] and special["close"]):
            return Session(d, None, None, special["note"])
        return Session(d, _dt.datetime.combine(d, hm(special["open"]), tz), _dt.datetime.combine(d, hm(special["close"]), tz),
                       special["note"])
    return Session(d, _dt.datetime.combine(d, hm(s["open"]), tz), _dt.datetime.combine(d, hm(s["close"]), tz))


def primary_session(d):
    """Whether the exchange calendar confirms a session, or None for unverified dates."""
    year = _cal()["years"].get(str(d.year))
    if not year or year.get("verified") != "primary":
        return None
    return session(d) is not None


def _market_phases(d):
    effective = [entry for entry in _cal().get("market_phases", []) if entry["from"] <= d.isoformat()]
    return max(effective, key=lambda entry: entry["from"]) if effective else {}


def cash_auction_start(s):
    """Start of the auction for eligible securities on a regular session."""
    value = _market_phases(s.date).get("cash_auction_start") if not s.special else None
    return _dt.datetime.combine(s.date, _dt.time.fromisoformat(value), ist()) if value else None


def cash_final_close(s):
    """End of all cash closing-price discovery, including the closing auction."""
    value = _market_phases(s.date).get("cash_final_close") if not s.special else None
    return _dt.datetime.combine(s.date, _dt.time.fromisoformat(value), ist()) if value else s.close


def recorder_cutoff(d, *, derivatives_only=False):
    phase = _market_phases(d)
    key = "fo_record_until" if derivatives_only else "record_until"
    return phase.get(key, "15:30" if derivatives_only else "15:40")


def trading_days(start, end):
    """Trading days from start to end inclusive."""
    out, d = [], start
    while d <= end:
        if is_trading_day(d):
            out.append(d)
        d += _dt.timedelta(days=1)
    return out
