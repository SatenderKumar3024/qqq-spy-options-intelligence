"""Option value, Greeks and trade economics (F11-F31, F105-F116).

cp is +1 for a call and -1 for a put. T is in calendar years (ACT/365F).
Vega is per 1.00 of volatility and theta is per year unless a name says otherwise.
"""
import math
from datetime import timezone
from statistics import NormalDist

import numpy as np

N = NormalDist()
YEAR = 31_536_000


def intrinsic(S, K, cp): return max(cp * (S - K), 0.0)
def extrinsic(premium, S, K, cp): return premium - intrinsic(S, K, cp)
def log_moneyness(K, S): return math.log(K / S)


def years_to_expiry(now, expiry):
    """Both arguments must carry a timezone."""
    return max((expiry.astimezone(timezone.utc) - now.astimezone(timezone.utc)).total_seconds(), 0) / YEAR


def d1_d2(S, K, T, r, q, vol):
    s = vol * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + vol * vol / 2) * T) / s
    return d1, d1 - s


def bsm(S, K, T, r, q, vol, cp):
    if T <= 0 or vol <= 0:
        return intrinsic(S, K, cp)
    a, b = d1_d2(S, K, T, r, q, vol)
    return cp * (S * math.exp(-q * T) * N.cdf(cp * a) - K * math.exp(-r * T) * N.cdf(cp * b))


def european_call(S, K, T, r, q, vol): return bsm(S, K, T, r, q, vol, 1)
def european_put(S, K, T, r, q, vol): return bsm(S, K, T, r, q, vol, -1)


def american_crr(S, K, T, r, q, vol, cp, steps=400):
    if T <= 0 or vol <= 0:
        return intrinsic(S, K, cp)
    dt = T / steps
    u = math.exp(vol * math.sqrt(dt))
    p, df = (math.exp((r - q) * dt) - 1 / u) / (u - 1 / u), math.exp(-r * dt)
    v = np.maximum(cp * (S * u ** np.arange(steps, -steps - 1, -2.0) - K), 0)
    for i in range(steps - 1, -1, -1):
        s = S * u ** np.arange(i, -i - 1, -2.0)
        v = np.maximum(cp * (s - K), df * (p * v[:-1] + (1 - p) * v[1:]))
    return float(v[0])


def implied_volatility(price, S, K, T, r, q, cp, low=1e-4, high=5.0):
    """Bisection. Returns None when the price is outside what the model can produce."""
    if not bsm(S, K, T, r, q, low, cp) <= price <= bsm(S, K, T, r, q, high, cp):
        return None
    for _ in range(100):
        m = (low + high) / 2
        low, high = (m, high) if bsm(S, K, T, r, q, m, cp) < price else (low, m)
    return (low + high) / 2


def delta(S, K, T, r, q, vol, cp): return cp * math.exp(-q * T) * N.cdf(cp * d1_d2(S, K, T, r, q, vol)[0])
def gamma(S, K, T, r, q, vol): return math.exp(-q * T) * N.pdf(d1_d2(S, K, T, r, q, vol)[0]) / (S * vol * math.sqrt(T))
def vega(S, K, T, r, q, vol): return S * math.exp(-q * T) * N.pdf(d1_d2(S, K, T, r, q, vol)[0]) * math.sqrt(T)


def theta(S, K, T, r, q, vol, cp):
    a, b = d1_d2(S, K, T, r, q, vol)
    return (-S * math.exp(-q * T) * N.pdf(a) * vol / (2 * math.sqrt(T))
            - cp * r * K * math.exp(-r * T) * N.cdf(cp * b) + cp * q * S * math.exp(-q * T) * N.cdf(cp * a))


def call_theta(*a): return theta(*a, 1)
def put_theta(*a): return theta(*a, -1)
def rho(S, K, T, r, q, vol, cp): return cp * K * T * math.exp(-r * T) * N.cdf(cp * d1_d2(S, K, T, r, q, vol)[1])


def premium_change(delta, gamma, vega, theta, vanna, vomma, dS, dvol, dt):
    """Second-order estimate. Use full repricing for large moves."""
    return delta * dS + .5 * gamma * dS ** 2 + vega * dvol + theta * dt + vanna * dS * dvol + .5 * vomma * dvol ** 2


def advanced_greeks(S, K, T, r, q, vol, cp):
    """Central differences on the model, so every value matches the pricing code."""
    hs, hv, ht = S * 1e-3, 1e-3, T * 1e-3
    f = lambda s=S, k=K, t=T, v=vol: bsm(s, k, t, r, q, v, cp)
    D = lambda s=S, t=T, v=vol: delta(s, K, t, r, q, v, cp)
    G = lambda s=S, t=T, v=vol: gamma(s, K, t, r, q, v)
    V = lambda t=T, v=vol: vega(S, K, t, r, q, v)
    vomma = lambda v: (V(v=v + hv) - V(v=v - hv)) / (2 * hv)
    hk = K * 1e-3
    return dict(vanna=(D(v=vol + hv) - D(v=vol - hv)) / (2 * hv), charm=(D(t=T - ht) - D(t=T + ht)) / (2 * ht), vomma=vomma(vol),
                speed=(G(s=S + hs) - G(s=S - hs)) / (2 * hs), color=(G(t=T - ht) - G(t=T + ht)) / (2 * ht),
                zomma=(G(v=vol + hv) - G(v=vol - hv)) / (2 * hv), veta=(V(t=T - ht) - V(t=T + ht)) / (2 * ht),
                ultima=(vomma(vol + hv) - vomma(vol - hv)) / (2 * hv),
                dual_delta=(f(k=K + hk) - f(k=K - hk)) / (2 * hk), dual_gamma=(f(k=K + hk) - 2 * f() + f(k=K - hk)) / hk ** 2)


def elasticity(delta, S, premium): return delta * S / premium
def reprice(S_new, K, T, elapsed, vol_new, r, q, cp): return american_crr(S_new, K, max(T - elapsed, 0), r, q, vol_new, cp)
def parity_gap(call, put, S, K, T, r, q): return call - put - (S * math.exp(-q * T) - K * math.exp(-r * T))
def synthetic_forward(call, put, K, T, r): return K + math.exp(r * T) * (call - put)
def expiry_break_even(K, premium, cp): return K + cp * premium


def value_from_total_sd(S, K, sd, cp):
    """Value from the total standard deviation left before expiry. Rates are negligible within one day."""
    if sd < 1e-9:
        return intrinsic(S, K, cp)
    a = math.log(S / K) / sd + sd / 2
    return cp * (S * N.cdf(cp * a) - K * N.cdf(cp * (a - sd)))


def total_sd(price, S, K, cp, low=1e-6, high=.5):
    if not value_from_total_sd(S, K, low, cp) <= price <= value_from_total_sd(S, K, high, cp):
        return None
    for _ in range(80):
        m = (low + high) / 2
        low, high = (m, high) if value_from_total_sd(S, K, m, cp) < price else (low, m)
    return (low + high) / 2


# trade economics, all in option premium per share
def exit_bid(theoretical, exit_spread): return max(theoretical - exit_spread / 2, 0)
def premium_return(exit_, entry_ask, costs=0): return 100 * (exit_ - entry_ask - costs) / entry_ask
def maximum_entry(conservative_exit, required=.20, costs=0): return (conservative_exit - costs) / (1 + required)
def reference_ask(midpoint, spread): return midpoint + spread / 2
def minimum_indicative(ask, allowance, tick=.01): return max(tick, ask - allowance)
def entry_range(low, high): return (low, high) if low <= high else None
def favorable_move(target_bid, entry_ask, costs=0): return target_bid - entry_ask - costs
def adverse_move(entry_ask, stop_bid, costs=0): return entry_ask - stop_bid + costs
def efficiency(win, loss): return None if loss <= 0 else win / loss
def break_even_probability(win, loss, cost=0): return (loss + cost) / (win + loss)
def net_efficiency(expected_exit, entry_ask, costs=0): return (expected_exit - entry_ask - costs) / entry_ask
