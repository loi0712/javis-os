"""US market calendar: NYSE holidays, early closes, daylight saving, and the World paper account obeying them."""
import datetime as dt
import sys

import _paths  # noqa: F401

import market_calendar as mc
import market_live as ml
import market_paper as mp

_fails = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + ("" if cond else f"  {detail}"))
    if not cond:
        _fails.append(name)


def ts(y, mo, d, h, mi=0):
    return dt.datetime(y, mo, d, h, mi, tzinfo=dt.timezone.utc).timestamp()


# as published on nyse.com/markets/hours-calendars
NYSE = {
    2026: "01-01 01-19 02-16 04-03 05-25 06-19 07-03 09-07 11-26 12-25",
    2027: "01-01 01-18 02-15 03-26 05-31 06-18 07-05 09-06 11-25 12-24",
    2028: "01-17 02-21 04-14 05-29 06-19 07-04 09-04 11-23 12-25",
}
EARLY = {2026: ["11-27", "12-24"], 2027: ["11-26"], 2028: ["07-03", "11-24"]}
for y, days in NYSE.items():
    got = " ".join(sorted(d.strftime("%m-%d") for d in mc.us_holidays(y)))
    check(f"holidays {y} match NYSE", got == days, got)
    year = [dt.date(y, 1, 1) + dt.timedelta(days=i) for i in range(366)]
    got = [d.strftime("%m-%d") for d in year if d.year == y and mc.us_trading_day(d) and mc.us_close(d) == mc.EARLY_CLOSE]
    check(f"early closes {y} match NYSE", got == EARLY[y], got)

check("winter is UTC-5, summer UTC-4", mc.new_york(ts(2026, 12, 23, 20)).hour == 15 and mc.new_york(ts(2026, 7, 8, 20)).hour == 16)
check("clocks change on March 8 and November 1, 2026",
      [mc.new_york(ts(2026, 3, 8, h)).hour for h in (6, 7)] == [1, 3] and [mc.new_york(ts(2026, 11, 1, h)).hour for h in (5, 6)] == [1, 1])

ACC = {"last_entry": 0}


def world(*a):
    t = ts(*a)
    return mp.market_open("world", t), mp.entries_allowed("world", ACC, t)


check("Christmas: closed, no entries", world(2026, 12, 25, 19, 30) == (False, False))
check("Christmas: a forced run from the page still works", mp.entries_allowed("world", ACC, ts(2026, 12, 25, 19, 30), True))
check("ordinary winter day: entries in the last two hours", world(2026, 12, 28, 19, 30) == (True, True)
      and world(2026, 12, 28, 18, 30) == (True, False) and world(2026, 12, 28, 21) == (False, False))
check("ordinary summer day: the window moves with daylight saving", world(2026, 7, 8, 18, 30) == (True, True)
      and world(2026, 7, 8, 20, 30) == (False, False) and world(2026, 7, 8, 13, 30) == (True, False))
check("early close: entries before 13:00 New York", world(2026, 12, 24, 16, 30) == (True, True)
      and world(2026, 12, 24, 19, 30) == (False, False))
check("weekend: closed", world(2026, 12, 26, 19, 30) == (False, False))
check("crypto trades on US holidays", mp.market_open("crypto", ts(2026, 12, 25, 19, 30)))

s = mc.us_session(ts(2026, 12, 25, 19, 30))
check("the page is told the holiday and the next session", s["holiday"] == "christmas" and s["next_day"] == "2026-12-28", s)
s = mc.us_session(ts(2026, 12, 24, 19, 30))
check("after an early close the next session skips the holiday", s["early_close"] and s["next_day"] == "2026-12-28", s)
check("world data refreshes slowly on a holiday", ml.interval("world", ts(2026, 12, 25, 16)) == 1800
      and ml.interval("world", ts(2026, 12, 28, 16)) < 1800)

mc.EXTRA_CLOSED[dt.date(2026, 12, 28)] = "special"
check("a one-off closure can be added", world(2026, 12, 28, 19, 30) == (False, False))
mc.EXTRA_CLOSED.clear()

if _fails:
    print(f"\n{len(_fails)} FAIL")
    sys.exit(1)
print("\nall ok")
