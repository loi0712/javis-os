"""market_calendar.py - trading days and hours of the US stock market (NYSE and Nasdaq).

The holidays follow NYSE's published rules, so every year is covered without a list to maintain (checked against
the NYSE calendar for 2026-2028). Closures nobody can compute (a national day of mourning) go into EXTRA_CLOSED.
Daylight saving is worked out here too, so the result does not depend on a time zone database being installed.
"""
from __future__ import annotations

import datetime as _dt
from functools import lru_cache

EXTRA_CLOSED: dict[_dt.date, str] = {}  # one-off closures: {date: "special"}

OPEN = 9 * 60 + 30  # minutes after midnight, New York time
CLOSE = 16 * 60
EARLY_CLOSE = 13 * 60


def _nth(year: int, month: int, weekday: int, n: int) -> _dt.date:
    """The n-th given weekday (Monday = 0) of a month."""
    first = _dt.date(year, month, 1)
    return first + _dt.timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def _easter(year: int) -> _dt.date:
    """Gregorian Easter Sunday (anonymous algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    r = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * r) // 451
    month, day = divmod(h + r - 7 * m + 114, 31)
    return _dt.date(year, month, day + 1)


def _observed(d: _dt.date) -> _dt.date:
    """A Saturday holiday is kept on Friday, a Sunday one on Monday."""
    return d + _dt.timedelta(days={5: -1, 6: 1}.get(d.weekday(), 0))


@lru_cache(maxsize=64)
def us_holidays(year: int) -> dict[_dt.date, str]:
    """Full-day closures of a year: {date: holiday key}."""
    day = _dt.timedelta(days=1)
    out = {
        _nth(year, 1, 0, 3): "mlk",
        _nth(year, 2, 0, 3): "presidents",
        _easter(year) - 2 * day: "good_friday",
        _nth(year, 6, 0, 1) - 7 * day: "memorial",  # last Monday of May
        _observed(_dt.date(year, 7, 4)): "independence",
        _nth(year, 9, 0, 1): "labor",
        _nth(year, 11, 3, 4): "thanksgiving",
        _observed(_dt.date(year, 12, 25)): "christmas",
    }
    new_year = _dt.date(year, 1, 1)
    if new_year.weekday() != 5:  # on a Saturday NYSE does not move it into the old year
        out[_observed(new_year)] = "new_year"
    if year >= 2022:
        out[_observed(_dt.date(year, 6, 19))] = "juneteenth"
    return out


def us_holiday(d: _dt.date) -> str | None:
    return EXTRA_CLOSED.get(d) or us_holidays(d.year).get(d)


def us_trading_day(d: _dt.date) -> bool:
    return d.weekday() < 5 and not us_holiday(d)


def us_close(d: _dt.date) -> int:
    """Closing minute, New York time: 13:00 on July 3, the day after Thanksgiving and December 24."""
    if (d.month, d.day) in ((7, 3), (12, 24)) or d == _nth(d.year, 11, 3, 4) + _dt.timedelta(days=1):
        return EARLY_CLOSE
    return CLOSE


def new_york(now: float) -> _dt.datetime:
    """New York wall time (naive). Daylight saving: second Sunday of March 07:00 UTC to first Sunday of November 06:00 UTC."""
    utc = _dt.datetime.fromtimestamp(now, _dt.timezone.utc).replace(tzinfo=None)
    begin = _dt.datetime.combine(_nth(utc.year, 3, 6, 2), _dt.time(7))
    end = _dt.datetime.combine(_nth(utc.year, 11, 6, 1), _dt.time(6))
    return utc - _dt.timedelta(hours=4 if begin <= utc < end else 5)


def us_session(now: float) -> dict:
    """Where the US market stands: open or not, minutes to the close, and any holiday or early close today."""
    t = new_york(now)
    d, m = t.date(), t.hour * 60 + t.minute
    trading, close = us_trading_day(d), us_close(d)
    is_open = trading and OPEN <= m < close
    nxt = d
    while not us_trading_day(nxt) or (nxt == d and m >= close):
        nxt += _dt.timedelta(days=1)
    return {"open": is_open, "to_close": close - m if is_open else None, "date": d.isoformat(),
            "holiday": us_holiday(d) if d.weekday() < 5 else None,
            "early_close": trading and close == EARLY_CLOSE, "next_day": nxt.isoformat()}
