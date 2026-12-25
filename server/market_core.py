"""How much of a core index or coin position to hold: price signals and crowd-psychology signals, read together.

Pure functions over daily closes, shared by the live paper accounts and their replays (market_paper.py). Chosen on
2026-12-25 from 14 price and macro indicators and about 20 sentiment overlays, each scored on both halves of the
history (S&P 500 and Nasdaq funds since 2006, Bitcoin since 2018, funding since 2019) and on markets not used to
choose. Kept only what held in both halves and with the threshold moved up and down.

US index funds (SPY, QQQ): the average of two readings, then a brake.
  momentum   price above its level 252 sessions ago, looked at once a month
  volatility 12% target divided by the 20-session volatility, at most 1, looked at once a week
  credit     high-yield bonds (HYG) down 3% or more against Treasuries (IEF) over 40 sessions: big lenders are getting
             scared, half the position. Unlike the VIX, which cut too late, it helped in 6 of 6 stock indices.
Bitcoin: held above its 50-day average, sized by volatility (45% target), then crowd positioning from the futures market:
  funding over 0.06% a day (7-day average): buyers pay dearly to be leveraged, half the position
  funding under 0: the crowd is paid to be long, i.e. bets on a fall are crowded. Hold at least 20% even in a downtrend.

Tested and left out because they did not help in both halves: the Fear & Greed index in either direction, VIX over 30,
buying after a panic, trimming when the VIX is very low, RSI, MACD, picking the best indicators each year.
"""
from __future__ import annotations

import bisect
import datetime as _dt

CREDIT = ("HYG", "IEF")
VOL_TARGET = {"us": 0.12, "btc": 0.45}
HOT_FUNDING, FEAR_FLOOR = 6.0, 0.20     # basis points a day; share held when funding is negative


def _week(d: str):
    return _dt.date.fromisoformat(d).isocalendar()[:2]


def _anchor(dates: list, key) -> int:
    """Index of the first session of the current week or month (the day a weekly or monthly reading was taken)."""
    i, k = len(dates) - 1, key(dates[-1])
    while i > 0 and key(dates[i - 1]) == k:
        i -= 1
    return i


def _vol(closes: list, i: int, year: int) -> float:
    r = [closes[j] / closes[j - 1] - 1 for j in range(i - 19, i + 1)]
    return (sum(x * x for x in r) / 20 * year) ** 0.5


def credit_change(hyg: dict, ief: dict, day: str, sessions: int = 40) -> float | None:
    """Change of HYG against IEF over `sessions`, up to `day`. {date: close} in, None without enough history or when
    the last common close is over 10 days old (a dead feed must not look like calm)."""
    days = sorted(d for d in hyg if d in ief and d <= day)[-(sessions + 1):]
    if len(days) <= sessions or (_dt.date.fromisoformat(day) - _dt.date.fromisoformat(days[-1])).days > 10:
        return None
    a, b = days[0], days[-1]
    return (hyg[b] / ief[b]) / (hyg[a] / ief[a]) - 1


def funding_avg(funding: dict | None, day: str) -> float | None:
    """Mean of the last 7 daily funding sums in basis points, None when fewer than 7 or stale."""
    days = sorted(d for d in funding or {} if d <= day)[-7:]
    if len(days) < 7 or (_dt.date.fromisoformat(day) - _dt.date.fromisoformat(days[-1])).days > 3:
        return None
    return sum(funding[d] for d in days) / 7 * 1e4


def us_target(dates: list, closes: list, credit: float | None, credit_cut: float = 0.03) -> dict | None:
    """Share (0..1) of an index fund's full weight to hold, with the readings behind it. None: not enough history."""
    m, w = _anchor(dates, lambda d: d[:7]), _anchor(dates, _week)
    if m < 252 or w < 20:
        return None
    mom = closes[m] / closes[m - 252] - 1
    vol = _vol(closes, w, 252)
    size = min(1.0, VOL_TARGET["us"] / max(vol, 0.01))
    share = ((1.0 if mom > 0 else 0.0) + size) / 2
    stress = credit is not None and credit < -credit_cut
    return {"share": share * (0.5 if stress else 1.0), "mom12": round(mom * 100, 1), "vol": round(vol * 100, 1),
            "credit": None if credit is None else round(credit * 100, 1), "stress": stress}


def btc_target(dates: list, closes: list, funding: float | None) -> dict | None:
    w = _anchor(dates, _week)
    if len(closes) < 60 or w < 20:
        return None
    ma50 = sum(closes[-50:]) / 50
    vol = _vol(closes, w, 365)
    up = closes[-1] > ma50
    share = min(1.0, VOL_TARGET["btc"] / max(vol, 0.01)) if up else 0.0
    hot, fear = funding is not None and funding > HOT_FUNDING, funding is not None and funding < 0
    if hot:
        share *= 0.5
    if fear:
        share = max(share, FEAR_FLOOR)
    return {"share": share, "ma50_gap": round((closes[-1] / ma50 - 1) * 100, 1), "vol": round(vol * 100, 1),
            "funding": None if funding is None else round(funding, 2), "hot": hot, "fear": fear}


def targets(symbols, bars: dict, day: str, funding: dict | None = None, credit_cut: float = 0.03) -> dict:
    """{symbol: reading} using closes up to and including `day`. bars = {symbol: {"d": [...], "c": [...]}}."""
    out, credit = {}, None
    if "bitcoin" not in symbols:
        legs = []
        for s in CREDIT:
            b = bars.get(s) or {"d": [], "c": []}
            n = bisect.bisect_right(b["d"], day)
            legs.append(dict(zip(b["d"][max(0, n - 60):n], b["c"][max(0, n - 60):n])))
        credit = credit_change(legs[0], legs[1], day)
    for s in symbols:
        b = bars.get(s)
        if not b:
            continue
        n = bisect.bisect_right(b["d"], day)
        if not n or (_dt.date.fromisoformat(day) - _dt.date.fromisoformat(b["d"][n - 1])).days > 10:
            continue
        d, c = b["d"][max(0, n - 320):n], b["c"][max(0, n - 320):n]
        t = btc_target(d, c, funding_avg(funding, day)) if s == "bitcoin" else us_target(d, c, credit, credit_cut)
        if t:
            out[s] = t
    return out
