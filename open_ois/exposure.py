"""Option positioning (F32-F43). Rows are dicts: strike, cp, oi, volume, gamma, delta, vega, theta, vanna, charm.

sign maps a row to assumed positioning. The default (calls +1, puts -1) is an ASSUMPTION, not dealer inventory.
"""


def assumed_sign(row): return row["cp"]
def put_call_ratio(rows, field="volume"): return sum(r[field] for r in rows if r["cp"] < 0) / sum(r[field] for r in rows if r["cp"] > 0)
def volume_to_oi(volume, oi): return None if oi == 0 else volume / oi
def premium_turnover(trades, multiplier=100): return sum(p * q * multiplier for p, q in trades)
def weighted_strike(rows, field="oi"): return sum(r["strike"] * r[field] for r in rows) / sum(r[field] for r in rows)


def strike_concentration(rows, field="oi"):
    t = sum(r[field] for r in rows)
    return sum((r[field] / t) ** 2 for r in rows)


def gross_gex(rows, S, m=100): return sum(abs(r["gamma"]) * r["oi"] * m * S * S * .01 for r in rows)
def signed_gex(rows, S, m=100, sign=assumed_sign): return sum(sign(r) * r["gamma"] * r["oi"] * m * S * S * .01 for r in rows)
def dollar_delta(rows, S, m=100, sign=assumed_sign): return sum(sign(r) * r["delta"] * r["oi"] * m * S for r in rows)
def _sum(rows, f, m, sign): return sum(sign(r) * r[f] * r["oi"] * m for r in rows)
def vega_theta_exposure(rows, m=100, sign=assumed_sign): return _sum(rows, "vega", m, sign), _sum(rows, "theta", m, sign)
def vanna_charm_exposure(rows, m=100, sign=assumed_sign): return _sum(rows, "vanna", m, sign), _sum(rows, "charm", m, sign)


def gex_by_strike(rows, S, m=100):
    out = {}
    for r in rows:
        out[r["strike"]] = out.get(r["strike"], 0) + assumed_sign(r) * r["gamma"] * r["oi"] * m * S * S * .01
    return dict(sorted(out.items()))


def walls(rows, S):
    """Strikes holding the most call gamma and the most put gamma."""
    pick = lambda cp: max((r for r in rows if r["cp"] == cp), key=lambda r: r["gamma"] * r["oi"])["strike"]
    return pick(1), pick(-1)


def gamma_flip(profile, low, high, steps=200):
    """Root of profile(spot) nearest the middle of [low, high]. None when the sign never changes."""
    xs = [low + (high - low) * i / steps for i in range(steps + 1)]
    ys = [profile(x) for x in xs]
    roots = [a - ya * (b - a) / (yb - ya) for a, b, ya, yb in zip(xs, xs[1:], ys, ys[1:]) if ya * yb < 0]
    roots += [x for x, before, y, after in zip(xs[1:], ys, ys[1:], ys[2:]) if y == 0 and before * after < 0]  # root exactly on the grid
    return min(roots, key=lambda x: abs(x - (low + high) / 2)) if roots else None


def max_pain(rows):
    pain = lambda x: sum(r["oi"] * max(r["cp"] * (x - r["strike"]), 0) for r in rows)
    return min(sorted({r["strike"] for r in rows}), key=pain)
