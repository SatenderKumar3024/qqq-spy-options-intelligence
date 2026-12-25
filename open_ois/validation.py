"""Field-level data checks. A bad optional field gets a label; it does not stop the report."""


def check_bars(bars):
    bad = []
    for i, b in enumerate(bars):
        if not b["l"] <= min(b["o"], b["c"]) <= max(b["o"], b["c"]) <= b["h"]:
            bad.append((i, "OHLC order"))
        if b["v"] < 0:
            bad.append((i, "negative volume"))
        if i and b["t"] <= bars[i - 1]["t"]:
            bad.append((i, "duplicate or unordered time"))
    return bad


def check_quote(q, spread_warning=.12):
    if q.get("bid") is None or q.get("ask") is None:
        return "Q4", "missing quote"
    if q["bid"] < 0 or q["ask"] < q["bid"]:
        return "Q4", "crossed or negative quote"
    if q["ask"] == 0:
        return "Q4", "no offer"
    if (q["ask"] - q["bid"]) / ((q["ask"] + q["bid"]) / 2) > spread_warning:
        return "Q3", "wide spread"
    return "Q1", "ok"


def check_greeks(q, cp):
    d, g = q.get("delta"), q.get("gamma")
    if d is None or g is None:
        return "MISSING"
    return "ok" if 0 <= cp * d <= 1 and g >= 0 else "invalid"


def quality_score(completeness, freshness, consistency, maths, provenance):
    """0-100. This is data quality, never a trading probability."""
    return .30 * completeness + .25 * freshness + .20 * consistency + .15 * maths + .10 * provenance
