"""Prices, trend, volume and microstructure (F01-F10, F74-F89, F117-F123)."""
import math
from statistics import mean, median, stdev


def simple_return(now, before): return (now - before) / before
def log_return(now, before): return math.log(now / before)
def z_score(x, history): return (x - mean(history)) / stdev(history)


def covariance(x, y):
    mx, my = mean(x), mean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (len(x) - 1)


def correlation(x, y): return covariance(x, y) / (stdev(x) * stdev(y))
def beta(asset, market): return covariance(asset, market) / covariance(market, market)


def economic_surprise(actual, consensus, mean_surprise, surprise_sd):
    return (actual - consensus - mean_surprise) / surprise_sd


def index_contribution(weights, returns): return sum(w * r for w, r in zip(weights, returns))
def futures_basis(future, spot): return future - spot


def gap(premarket, previous_close):
    g = premarket - previous_close
    return g, 100 * g / previous_close


def quote(bid, ask):
    """Midpoint, spread and relative spread."""
    if bid < 0 or ask < bid:
        raise ValueError("crossed or negative quote")
    mid = (bid + ask) / 2
    return mid, ask - bid, (ask - bid) / mid


def vwap(prices, volumes): return sum(p * v for p, v in zip(prices, volumes)) / sum(volumes)
def anchored_vwap(prices, volumes, anchor): return vwap(prices[anchor:], volumes[anchor:])
def relative_volume(current, same_time_history): return current / mean(same_time_history)


def true_range(high, low, previous_close):
    return max(high - low, abs(high - previous_close), abs(low - previous_close))


def wilder(values, n=14):
    a = mean(values[:n])
    for v in values[n:]:
        a = (a * (n - 1) + v) / n
    return a


def atr(ranges, n=14): return wilder(ranges, n)


def ema(prices, n):
    a, e = 2 / (n + 1), prices[0]
    for p in prices[1:]:
        e = a * p + (1 - a) * e
    return e


def rsi(closes, n=14):
    d = [b - a for a, b in zip(closes, closes[1:])]
    if len(d) < n:
        return None
    up, down = wilder([max(x, 0) for x in d], n), wilder([max(-x, 0) for x in d], n)
    return 100.0 if down == 0 else 100 - 100 / (1 + up / down)


def adx(high, low, close, n=14):
    plus, minus, tr = [], [], []
    for i in range(1, len(close)):
        u, d = high[i] - high[i - 1], low[i - 1] - low[i]
        plus.append(u if u > d and u > 0 else 0)
        minus.append(d if d > u and d > 0 else 0)
        tr.append(true_range(high[i], low[i], close[i - 1]))
    dx = []
    for i in range(n, len(tr) + 1):
        t = wilder(tr[:i], n)
        p, m = 100 * wilder(plus[:i], n) / t, 100 * wilder(minus[:i], n) / t
        dx.append(0 if p + m == 0 else 100 * abs(p - m) / (p + m))
    return wilder(dx, n)


def momentum_z(current_return, history): return z_score(current_return, history)
def relative_strength(instrument_return, benchmark_return): return instrument_return - benchmark_return
def order_book_imbalance(bid_size, ask_size): return (bid_size - ask_size) / (bid_size + ask_size)
def microprice(bid, ask, bid_size, ask_size): return (ask * bid_size + bid * ask_size) / (bid_size + ask_size)


# trades are (aggressor sign, price, quantity[, delta])
def signed_premium_flow(trades, multiplier=100): return sum(s * p * q * multiplier for s, p, q, *_ in trades)
def signed_delta_flow(trades, multiplier=100): return sum(s * d * q * multiplier for s, _, q, d in trades)
def cumulative_signed_volume(trades): return sum(s * q for s, _, q, *_ in trades)
def effective_spread(sign, trade_price, midpoint): return 2 * sign * (trade_price - midpoint)


def absolute_discrepancy(a, b): return abs(a - b)
def relative_discrepancy(a, b, reference): return abs(a - b) / abs(reference)
def bps_discrepancy(a, b, reference): return 1e4 * relative_discrepancy(a, b, reference)
def spread_discrepancy(a, b, spread, tick=.01): return abs(a - b) / max(spread, tick)


def mad(values):
    m = median(values)
    return median(abs(v - m) for v in values)


def robust_z(x, values):
    """None when MAD is zero, so a flat history never divides by zero."""
    d = mad(values)
    return None if d == 0 else .67449 * (x - median(values)) / d


def adaptive_tolerance(spread, discrepancy_sd, tick=.01): return max(2 * tick, 1.5 * spread, 3 * discrepancy_sd)
