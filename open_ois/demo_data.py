"""A made-up market, so the whole system runs without any data feed. Every price here is invented."""
import json
import math
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

from . import ROOT
from .options import N, value_from_total_sd

NY = ZoneInfo("America/New_York")
SESSION = date(2030, 1, 7)  # a Monday far from any real report


def _weekdays(end, n):
    out, d = [], end
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d -= timedelta(days=1)
    return out[::-1]


def _instrument(ticker, start, vol, seed):
    rng = np.random.default_rng(seed)
    dates = _weekdays(SESSION - timedelta(days=3), 260)
    shape = .55 + 1.9 * np.exp(-np.arange(390) / 28) + .5 * np.exp(-(389 - np.arange(390)) / 25)
    shape = shape / math.sqrt((shape ** 2).sum())
    price, daily, m1 = start, [], []
    for i, d in enumerate(dates):
        price *= math.exp(rng.normal(.0002, vol * .55))
        path = price * np.exp(np.cumsum(rng.normal(.0008 / 390, vol * .8 * shape)))
        opens = np.r_[price, path[:-1]]
        wick = np.abs(rng.normal(0, vol * .45 * shape, (2, 390))) * price
        hi, lo = np.maximum(opens, path) + wick[0], np.minimum(opens, path) - wick[1]
        volume = (rng.uniform(.6, 1.4, 390) * shape * 4e6).astype(int)
        t0 = datetime(d.year, d.month, d.day, 9, 30, tzinfo=NY)
        r = lambda x: round(float(x), 2)
        day = [dict(t=t0 + timedelta(minutes=j), o=r(opens[j]), h=r(max(hi[j], opens[j], path[j])), l=r(min(lo[j], opens[j], path[j])), c=r(path[j]), v=int(volume[j])) for j in range(390)]
        for b in day:
            b["h"], b["l"] = max(b["h"], b["o"], b["c"]), min(b["l"], b["o"], b["c"])
        if i >= len(dates) - 21:
            m1 += day
        daily.append(dict(t=t0, o=day[0]["o"], h=max(b["h"] for b in day), l=min(b["l"] for b in day), c=day[-1]["c"], v=int(volume.sum())))
        price = day[-1]["c"]
    from .structure import resample
    last = [b for b in m1 if b["t"].date() == dates[-1]]
    m5 = resample(last, 5)
    for b in m5:
        b["a"] = (b["h"] + b["l"] + b["c"]) / 3 * b["v"]
    S = round(price * (1 - .0004), 2)
    chain, base = {}, vol * .95
    for K in range(round(price) - 14, round(price) + 15):
        m = (K - price) / price
        for cp, right in ((1, "C"), (-1, "P")):
            sd = base * (1 - 4.0 * m + 60 * m * m)
            v = value_from_total_sd(price, K, sd, cp)
            half = max(.01, round(v * .006, 2))
            bid = round(max(v - half, .01), 2)
            z = math.log(price / K) / sd + sd / 2
            size = math.exp(-abs(m) / .012) * (3 if K % 5 == 0 else 1)
            chain[f"{right}{K}"] = dict(bid=bid, ask=round(bid + 2 * half, 2), volume=int(size * rng.uniform(9000, 26000)) + 5,
                                        oi=int(size * rng.uniform(900, 4200) * (1.25 if cp * m > 0 else .7)) + 5, iv=round(100 * sd * math.sqrt(252), 1),
                                        delta=cp * N.cdf(cp * z), gamma=N.pdf(z) / (price * sd), theta=-price * sd * N.pdf(z) / 2, vega=price * N.pdf(z) * sd / (100 * sd * math.sqrt(252)))
    return dict(daily=daily, m1=m1, session_m5=m5, after_hours=dict(last=S, high=round(price * 1.0006, 2), low=round(price * .9988, 2)), chain=chain, spread=.02)


def demo_snapshot():
    context = json.loads((ROOT / "examples" / "context.demo.json").read_text(encoding="utf-8"))
    return dict(meta=dict(mode="HYPOTHETICAL DESIGN DEMONSTRATION", demo=True, expiry=SESSION, session=SESSION,
                          generated=datetime(2030, 1, 5, 9, 0, tzinfo=NY), cutoff=datetime(2030, 1, 4, 17, 0, tzinfo=NY), quote_time=datetime(2030, 1, 4, 16, 0, tzinfo=NY)),
                context=context, instruments=dict(QQQ=_instrument("QQQ", 200, .0105, 8), SPY=_instrument("SPY", 300, .0075, 85)))
