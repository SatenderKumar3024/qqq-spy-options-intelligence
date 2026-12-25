"""Candles, swings, volume profile and gaps. A bar is a dict: t, o, h, l, c, v and optionally a (dollar turnover)."""
from .market import ema, rsi


def aggregate(bars):
    out = dict(t=bars[0]["t"], o=bars[0]["o"], h=max(b["h"] for b in bars), l=min(b["l"] for b in bars), c=bars[-1]["c"], v=sum(b["v"] for b in bars))
    if all("a" in b for b in bars):
        out["a"] = sum(b["a"] for b in bars)
    return out


def _group(bars, key):
    g = {}
    for b in bars:
        g.setdefault(key(b), []).append(b)
    return g


def by_day(bars): return _group(bars, lambda b: b["t"].date())


def resample(bars, minutes):
    """Bars are anchored to the 09:30 open."""
    return [aggregate(v) for v in _group(bars, lambda b: (b["t"].date(), (b["t"].hour * 60 + b["t"].minute - 570) // minutes)).values()]


def weekly(daily): return [aggregate(v) for v in _group(daily, lambda b: b["t"].isocalendar()[:2]).values()]


def session_vwap(bars):
    """Uses dollar turnover when the feed has it, otherwise the typical price."""
    return sum(b.get("a", (b["h"] + b["l"] + b["c"]) / 3 * b["v"]) for b in bars) / sum(b["v"] for b in bars)


def swings(bars, n=2):
    """Confirmed swing highs and lows with n bars on each side."""
    r = range(n, len(bars) - n)
    hi = [(i, bars[i]["h"]) for i in r if bars[i]["h"] == max(b["h"] for b in bars[i - n:i + n + 1])]
    lo = [(i, bars[i]["l"]) for i in r if bars[i]["l"] == min(b["l"] for b in bars[i - n:i + n + 1])]
    return hi, lo


def read_structure(bars):
    c, (h, l) = [b["c"] for b in bars], swings(bars)
    if len(h) < 2 or len(l) < 2:
        return dict(bias="UNAVAILABLE", swing="n/a", event="n/a", ema="n/a", rsi=None, high=None, low=None)
    hh, hl = h[-1][1] > h[-2][1], l[-1][1] > l[-2][1]
    trend = 1 if hh and hl else -1 if not hh and not hl else 0
    event = ("BOS up" if hh else "CHoCH up") if c[-1] > h[-1][1] else ("BOS dn" if not hl else "CHoCH dn") if c[-1] < l[-1][1] else "Inside"
    e9, e21, r = ema(c, 9), ema(c, 21), rsi(c)
    e = 1 if c[-1] > e9 > e21 else -1 if c[-1] < e9 < e21 else 0
    s = trend + e + (0 if r is None else 1 if r > 55 else -1 if r < 45 else 0)
    return dict(bias="BULL" if s >= 2 else "BEAR" if s <= -2 else "NEUTRAL" if s == 0 else "RANGE",
                swing=f"{'HH' if hh else 'LH'}/{'HL' if hl else 'LL'}", event=event,
                ema={1: "Above", -1: "Below", 0: "Mixed"}[e], rsi=r, high=h[-1][1], low=l[-1][1])


def volume_profile(bars, size=.10, area=.70):
    """Spreads each bar's volume evenly over its range. An estimate, not trade-level data."""
    p = {}
    for b in bars:
        a, z = int(b["l"] / size), int(b["h"] / size)
        for k in range(a, z + 1):
            p[k] = p.get(k, 0) + b["v"] / (z - a + 1)
    poc = max(p, key=p.get)
    lo = hi = poc
    total, got = sum(p.values()), p[poc]
    while got < area * total and (lo > min(p) or hi < max(p)):
        up, dn = p.get(hi + 1, 0), p.get(lo - 1, 0)
        if hi < max(p) and (up > dn or lo <= min(p)):
            hi, got = hi + 1, got + up
        else:
            lo, got = lo - 1, got + dn
    core = {k: v for k, v in p.items() if lo < k < hi} or p
    return dict(poc=(poc + .5) * size, vah=(hi + 1) * size, val=lo * size, lvn=(min(core, key=core.get) + .5) * size)


def fair_value_gaps(bars, minimum):
    """Three-bar gaps inside one session that later bars have not filled."""
    out = []
    for i in range(2, len(bars)):
        a, b, later = bars[i - 2], bars[i], bars[i + 1:]
        if a["t"].date() != b["t"].date():
            continue
        if b["l"] - a["h"] >= minimum:
            top = min([b["l"]] + [k["l"] for k in later])
            if top > a["h"]:
                out.append(("Bull", a["h"], top))
        if a["l"] - b["h"] >= minimum:
            low = max([b["h"]] + [k["h"] for k in later])
            if low < a["l"]:
                out.append(("Bear", low, a["l"]))
    return out


def equal_levels(bars, side, price, tolerance):
    """Nearest pair of matching swing highs (+1) or lows (-1). Returns (level, swept) or None."""
    pts, best = swings(bars)[0 if side > 0 else 1], None
    for x in range(len(pts)):
        for y in range(x + 1, len(pts)):
            if pts[y][0] - pts[x][0] >= 4 and abs(pts[x][1] - pts[y][1]) <= tolerance:
                lv = max(pts[x][1], pts[y][1]) if side > 0 else min(pts[x][1], pts[y][1])
                swept = any(b["h"] > lv + .005 if side > 0 else b["l"] < lv - .005 for b in bars[pts[y][0] + 1:])
                if best is None or abs(lv - price) < abs(best[0] - price) and (not swept or best[1]):
                    best = (lv, swept)
    return best
