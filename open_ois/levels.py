"""Entry levels, buffers, targets and invalidation (F90-F104)."""
import math
from statistics import median

SCORE = {"proximity": .40, "reaction": .35, "confluence": .25}


def level_score(proximity=None, reaction=None, confluence=None):
    """Weighted 0-100 score. Missing parts are left out and the coverage is returned."""
    got = {k: v for k, v in dict(proximity=proximity, reaction=reaction, confluence=confluence).items() if v is not None}
    w = sum(SCORE[k] for k in got)
    return (sum(SCORE[k] * v for k, v in got.items()) / w if w else None), w


def opening_atr(one_minute_ranges): return median(one_minute_ranges)
def entry_buffer(opening_atr_, spread, tick=.01): return max(2 * tick, .5 * spread, .20 * opening_atr_)


def buffer_fallback(comparable_ranges):
    """Used when opening ATR is unavailable. None means the buffer is MISSING."""
    return .20 * median(comparable_ranges) if comparable_ranges else None


def call_trigger(resistance, buffer): return math.ceil(round((resistance + buffer) * 100, 6)) / 100
def put_trigger(support, buffer): return math.floor(round((support - buffer) * 100, 6)) / 100


def call_reclaim(level, buffer, closes):
    """Needs a close below the level and then a close back above it."""
    lost = next((i for i, c in enumerate(closes) if c < level), None)
    return level + buffer if lost is not None and any(c > level for c in closes[lost:]) else None


def put_rejection(level, buffer, closes):
    tested = next((i for i, c in enumerate(closes) if c > level), None)
    return level - buffer if tested is not None and any(c < level for c in closes[tested:]) else None


def pullback_zone(level, buffer): return level - buffer, level + buffer
def displacement(side, price, activation): return side * (price - activation)
def maximum_chase(expected_move, k=.25): return k * expected_move


def target(entry, expected_move, side, fraction, barrier=None):
    t = entry + side * fraction * expected_move
    return barrier if barrier is not None and side * (barrier - t) < 0 else t


def target_1(entry, expected_move, side, barrier=None): return target(entry, expected_move, side, .5, barrier)
def target_2(entry, expected_move, side, barrier=None): return target(entry, expected_move, side, 1.0, barrier)
def invalidation(structure, buffer, side): return structure - side * buffer
def invalidation_buffer(entry_buffer_, opening_atr_): return max(entry_buffer_, .35 * opening_atr_)


def room_rule(winner, levels, side, move, min_gap):
    """First level within one expected move that leaves half a move of clear room. PROVISIONAL.

    Returns (level, is_clear, room). If no level is clear, the one with the most room wins.
    """
    edges = sorted((v for v in levels if 0 <= side * (v - winner) <= move), key=lambda v: side * v)

    def room(v):
        ahead = [side * (u - v) for u in levels if side * (u - v) > min_gap]
        return min(ahead) if ahead else math.inf
    for v in edges:
        if room(v) >= .5 * move:
            return v, True, room(v)
    best = max(edges, key=room)
    return best, False, room(best)
