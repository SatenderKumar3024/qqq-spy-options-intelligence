"""Scores, grades, gates and the opportunity state machine (F124-F126)."""
import math

from . import load_config

REGIME = {"normal": (.20, .45, .35), "event": (.35, .35, .30), "gamma": (.15, .55, .30),
          "momentum": (.15, .35, .50), "range": (.15, .50, .35), "mixed": (.20, .45, .35)}
DESK = {"DM01": {"A01": .35, "A02": .30, "A03": .35}, "DM02": {"A04": .35, "A05": .30, "A06": .35},
        "DM03": {"A07": .40, "A08": .25, "A09": .35}}
ROLES = {"Macro and news": ("A01", "A02"), "Technical and structure": ("A07",), "Options and volatility": ("A04", "A06"),
         "Gamma and positioning": ("A05",), "Futures and leaders": ("A03",)}


def signal_score(z): return 100 * math.tanh(z / 2)


def analyst_score(evidence):
    """evidence: [(weight, score or None)]. Returns (score, coverage). A missing analyst is None, not neutral."""
    got = [(w, s) for w, s in evidence if s is not None]
    w = sum(a for a, _ in got)
    return (sum(a * s for a, s in got) / w if w else None), w / sum(a for a, _ in evidence)


def executive_score(d1, d2, d3, regime="normal"):
    return sum(w * d for w, d in zip(REGIME[regime], (d1, d2, d3)))


def vote(score): return "MISSING" if score is None else "CALL" if score >= 20 else "PUT" if score <= -20 else "NEUTRAL"


def bias(score):
    a, side = abs(score), "CALL" if score > 0 else "PUT"
    return f"STRONG {side} BIAS" if a >= 60 else f"CONDITIONAL {side} BIAS" if a >= 30 else "WAIT"


def organisation(evidence, regime="normal"):
    """Nine analysts -> three managers -> one executive score, for one instrument."""
    analysts = {k: analyst_score(v) for k, v in evidence.items()}
    desks = {}
    for d, weights in DESK.items():
        got = {a: w for a, w in weights.items() if analysts[a][0] is not None}
        desks[d] = sum(w * analysts[a][0] for a, w in got.items()) / sum(got.values()) if got else 0.0
    score = executive_score(*desks.values(), regime)
    roles = {}
    for name, codes in ROLES.items():
        s = [analysts[c][0] for c in codes if analysts[c][0] is not None]
        m = sum(s) / len(s) if s else None
        roles[name] = None if m is None else (0 if abs(m) < 20 else 1 if abs(m) < 60 else 2) * (1 if m > 0 else -1)
    return dict(analysts=analysts, desks=desks, score=score, bias=bias(score), roles=roles,
                coverage=sum(c for _, c in analysts.values()) / len(analysts),
                votes={v: sum(vote(s) == v for s, _ in analysts.values()) for v in ("CALL", "PUT", "NEUTRAL", "MISSING")})


def support(roles, side):
    v = [side * s for s in roles.values() if s is not None]
    return dict(agree=sum(x > 0 for x in v), neutral=sum(x == 0 for x in v), against=sum(x < 0 for x in v), valid=len(v),
                percent=100 * sum(x > 0 for x in v) / len(v) if v else None)


def confidence(percent, coverage, live_ready):
    if percent is None or percent < 40:
        return "INSUFFICIENT EVIDENCE"
    if not live_ready:
        return "LOW"
    return "HIGH" if percent >= 80 and coverage >= .7 else "MODERATE" if percent >= 60 and coverage >= .7 else "LOW"


def grade(r1, r2, usable, percent, minimum=1.3):
    if not usable or percent is None:
        return "D"
    return "A" if r1 >= minimum and percent >= 80 else "B" if r2 >= minimum and percent >= 60 else "C" if r2 >= minimum else "D"


GATES = ["session", "etf_quote", "option_quote", "trigger", "structure", "spread", "event", "premium", "tp2", "tp1", "risk_budget"]
ADVISORY = {"tp1", "risk_budget"}  # shown, but they do not block a research decision


def check_gates(live=None, structure_ok=None, r1=0, r2=0, settings=None):
    """live is None before the open, so every live gate is PENDING."""
    s = settings or load_config("settings")
    p = lambda ok: "PENDING" if ok is None else "PASS" if ok else "FAIL"
    v = live or {}
    age = lambda k, limit: None if v.get(k) is None else v[k] <= limit
    rr = s["minimum_reward_risk"]
    return dict(session=p(v.get("in_window")), etf_quote=p(age("etf_age_s", s["etf_quote_max_age_s"])),
                option_quote=p(age("option_age_s", s["option_quote_max_age_s"])), trigger=p(v.get("trigger_closed")),
                structure="FAIL" if structure_ok is False else p(v.get("structure_ok")), spread=p(age("spread", s["spread_max"])),
                event=p(v.get("event_clear")), premium=p(None if v.get("ask") is None else v["ask"] <= v["maximum"]),
                tp2="PASS" if r2 >= rr else "FAIL", tp1="PASS" if r1 >= rr else "FAIL", risk_budget="UNAVAILABLE")


def decide(setups):
    """setups: {(ticker, 'CALL'|'PUT'): dict(grade, gates, percent, r2)}. One decision for the whole system."""
    good = [k for k, v in setups.items() if v["grade"] in "ABC" and v["gates"]["structure"] != "FAIL"]
    if not good:
        return "NO TRADE", None
    best = max(good, key=lambda k: (-ord(setups[k]["grade"]), setups[k]["percent"], setups[k]["r2"]))
    needed = [s for g, s in setups[best]["gates"].items() if g not in ADVISORY]
    if "FAIL" in needed:
        return "NO TRADE", best
    return (" ".join(best) if all(s == "PASS" for s in needed) else "WAIT FOR CONFIRMATION"), best


class Monitor:
    """Follows one published setup. Feed it completed one-minute bars. It never places an order."""
    END = {"TARGET_2_REACHED", "INVALIDATED", "EXPIRED"}

    def __init__(self, side, trigger, t1, t2, stop, maximum, chase, spread_max=.12):
        self.side, self.trigger, self.t1, self.t2, self.stop = side, trigger, t1, t2, stop
        self.maximum, self.chase, self.spread_max = maximum, chase, spread_max
        self.state, self.alerts, self._last = "PUBLISHED", [], None

    def _to(self, state, why):
        if state != self.state or why != self._last:  # no duplicate alerts
            self.state, self._last = state, why
            self.alerts.append((state, why))
        return self.state

    def update(self, close, high, low, bid=None, ask=None, in_window=True, event_clear=True):
        s = self.side
        if self.state in self.END:
            return self.state
        if not in_window:
            return self._to("EXPIRED", "The entry window has closed")
        best, worst = (high, low) if s > 0 else (low, high)
        if self.state in ("TRACKING", "TARGET_1_REACHED"):
            stopped, t2 = s * (worst - self.stop) <= 0, s * (best - self.t2) >= 0
            t1 = self.state == "TRACKING" and s * (best - self.t1) >= 0
            if stopped and (t1 or t2):
                return self._to("UNVERIFIED", "One bar touched a target and the stop; the order is unknown")
            if stopped:
                return self._to("INVALIDATED", "The invalidation level was reached")
            if t2:
                return self._to("TARGET_2_REACHED", "The ETF reached target 2")
            return self._to("TARGET_1_REACHED", "The ETF reached target 1") if t1 else self.state
        if s * (close - self.trigger) < 0:
            return self._to("MONITORING", "Waiting for a close beyond the trigger")
        if not event_clear:
            return self._to("WATCH", "Trigger reached during an event pause")
        if s * (close - self.trigger) > self.chase:
            return self._to("WATCH", "Price is past the chase limit")
        if bid is None or ask is None or ask <= 0 or ask < bid:
            return self._to("UNVERIFIED", "No valid option quote")
        if ask > self.maximum:
            return self._to("WATCH", "UNDERLYING TRIGGER REACHED - PREMIUM ABOVE MAXIMUM")
        if 2 * (ask - bid) / (ask + bid) > self.spread_max:
            return self._to("WATCH", "The spread is too wide")
        self._to("TRIGGERED", "Every entry condition is verified")
        return self._to("TRACKING", "Following targets and invalidation")
