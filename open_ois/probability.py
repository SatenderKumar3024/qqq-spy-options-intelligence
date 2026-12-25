"""Scenario and scoring maths (F63-F73, F127-F131). Nothing here is a calibrated forecast."""
import math
from statistics import NormalDist, mean

import numpy as np

PHI = NormalDist().cdf


def probability_above(S, K, drift, vol, T): return PHI((math.log(S / K) + (drift - vol * vol / 2) * T) / (vol * math.sqrt(T)))


def risk_neutral_itm(S, K, T, r, q, vol, cp):
    d2 = (math.log(S / K) + (r - q - vol * vol / 2) * T) / (vol * math.sqrt(T))
    return PHI(cp * d2)


def bayes(likelihood, prior, evidence): return likelihood * prior / evidence


def conditional_frequency(events):
    """events: (in regime, happened). Returns the frequency and its sample size."""
    hit = [h for regime, h in events if regime]
    return (sum(hit) / len(hit) if hit else None), len(hit)


def simulate(S, step_sd, paths=2500, seed=7, drift=0.0):
    """Zero-drift paths by default. step_sd holds one standard deviation for each step."""
    sd = np.asarray(step_sd, float)
    z = np.random.default_rng(seed).standard_normal((paths, len(sd)))
    return S * np.exp(np.cumsum((drift - sd ** 2 / 2) + sd * z, axis=1))


def _first(hit): return np.where(hit.any(1), hit.argmax(1), 10 ** 9)
def touch(paths, target, side): return float((side * (paths - target) >= 0).any(1).mean())


def target_first(paths, target, stop, side):
    return float((_first(side * (paths - target) >= 0) < _first(side * (paths - stop) <= 0)).mean())


def premium_gain(changes): return mean(c > 0 for c in changes)
def expected_value(outcomes): return mean(outcomes)
def sampling_error(p, n): return math.sqrt(p * (1 - p) / n)
def brier(p, y): return mean((a - b) ** 2 for a, b in zip(p, y))


def log_loss(p, y, eps=1e-12):
    c = [min(max(a, eps), 1 - eps) for a in p]
    return -mean(b * math.log(a) + (1 - b) * math.log(1 - a) for a, b in zip(c, y))


def calibration_error(p, y, bins=10):
    groups = {}
    for a, b in zip(p, y):
        groups.setdefault(min(int(a * bins), bins - 1), []).append((a, b))
    return sum(len(g) / len(p) * abs(mean(a for a, _ in g) - mean(b for _, b in g)) for g in groups.values())


def calibration(p, y): return dict(brier=brier(p, y), log_loss=log_loss(p, y), ece=calibration_error(p, y))
def mae(f, o): return mean(abs(a - b) for a, b in zip(f, o))
def rmse(f, o): return math.sqrt(mean((a - b) ** 2 for a, b in zip(f, o)))
def bias(f, o): return mean(a - b for a, b in zip(f, o))
def favorable_excursion(entry, highs, lows, side): return max(max((h - entry) if side > 0 else (entry - l) for h, l in zip(highs, lows)), 0)
def adverse_excursion(entry, highs, lows, side): return max(max((entry - l) if side > 0 else (h - entry) for h, l in zip(highs, lows)), 0)
