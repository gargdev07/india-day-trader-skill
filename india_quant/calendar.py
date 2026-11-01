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


@dataclass(frozen=True)
class Session:
    date: _dt.date
    open: _dt.datetime
    close: _dt.datetime


def session(d, segment="cash"):
    """The regular session of `d` in IST, or None when NSE is closed."""
    if not is_trading_day(d):
        return None
    s = _cal()["sessions"].get(segment)
    if s is None:
        raise CalendarError("no session for segment %r" % segment)
    tz = ist()
    hm = lambda x: _dt.time(*map(int, x.split(":")))
    return Session(d, _dt.datetime.combine(d, hm(s["open"]), tz), _dt.datetime.combine(d, hm(s["close"]), tz))


def trading_days(start, end):
    """Trading days from start to end inclusive."""
    out, d = [], start
    while d <= end:
        if is_trading_day(d):
            out.append(d)
        d += _dt.timedelta(days=1)
    return out
