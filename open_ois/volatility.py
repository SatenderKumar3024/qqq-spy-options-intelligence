"""Volatility and expected movement (F44-F62)."""
import math
from statistics import mean, median, stdev


def historical_volatility(log_returns, periods=252): return stdev(log_returns) * math.sqrt(periods)


def realized(log_returns):
    v = sum(r * r for r in log_returns)
    return v, math.sqrt(v)


def parkinson(high, low): return sum(math.log(h / l) ** 2 for h, l in zip(high, low)) / (4 * len(high) * math.log(2))


def garman_klass(o, h, l, c):
    return mean(.5 * math.log(b / d) ** 2 - (2 * math.log(2) - 1) * math.log(e / a) ** 2 for a, b, d, e in zip(o, h, l, c))


def ewma_variance(previous, last_return, decay=.94): return decay * previous + (1 - decay) * last_return ** 2
def garch_variance(omega, alpha, beta, last_residual, previous): return omega + alpha * last_residual ** 2 + beta * previous
def iv_rank(iv, history): return 100 * (iv - min(history)) / (max(history) - min(history))
def iv_percentile(iv, history): return 100 * sum(h < iv for h in history) / len(history)
def variance_risk_premium(implied_variance, expected_realized): return implied_variance - expected_realized
def forward_variance(vol1, t1, vol2, t2): return (vol2 ** 2 * t2 - vol1 ** 2 * t1) / (t2 - t1)
def skew(iv25_call, iv25_put, iv_atm): return iv25_call - iv25_put, (iv25_call + iv25_put) / 2 - iv_atm
def total_variance(iv, T): return iv * iv * T
def svi(k, a, b, rho, m, eta): return a + b * (rho * (k - m) + math.sqrt((k - m) ** 2 + eta ** 2))
def expected_move(S, vol, T): return S * vol * math.sqrt(T)
def opening_share(day_returns, n): return sum(r * r for r in day_returns[:n]) / sum(r * r for r in day_returns)
def opening_expected_move(S, session_variance, share): return S * math.sqrt(session_variance * share)


def opening_fallback(opening_moves, provisional_share=.24):
    """Typical past opening move. The 24% share is a sensitivity scenario, not a market constant."""
    return median(abs(m) for m in opening_moves), provisional_share


def atm_straddle(call, put): return call + put


def risk_neutral_density(c_low, c_mid, c_high, dk, r=0, T=0):
    return math.exp(r * T) * (c_low - 2 * c_mid + c_high) / dk ** 2
