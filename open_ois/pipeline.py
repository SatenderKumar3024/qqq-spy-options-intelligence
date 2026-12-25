"""One market snapshot in, one complete analysis out. Same input, same output."""
import math
from datetime import time
from statistics import mean, median

import numpy as np

from . import decision, exposure, levels, load_config, market, options, probability, structure, volatility
from .adapters import occ_symbol

HOURS = (5, 15, 30, 60, 120)
FRAMES = {"1W": None, "1D": None, "4H": 240, "1H": 60, "30M": 30, "15M": 15, "5M": 5, "1M": 1}


def _returns(day): return [math.log(day[0]["c"] / day[0]["o"])] + [math.log(b["c"] / a["c"]) for a, b in zip(day, day[1:])]


def _reactions(blocks, x, side, tol):
    """Past five-minute touches of x that then moved away without breaking it."""
    n = 0
    for i in range(len(blocks) - 6):
        b, nxt = blocks[i], blocks[i + 1:i + 7]
        far, near = ("h", "l") if side > 0 else ("l", "h")
        if abs(b[far] - x) <= tol and all(side * (k[far] - x) <= tol for k in nxt) and any(side * (x - k[near]) > 3 * tol for k in nxt):
            n += 1
    return n


def _last_week(daily, session):
    """High and low of the last full ISO week before the session's own week."""
    old = [b for b in daily if b["t"].isocalendar()[:2] < session.isocalendar()[:2]]
    w = [b for b in old if b["t"].isocalendar()[:2] == old[-1]["t"].isocalendar()[:2]]
    return max(b["h"] for b in w), min(b["l"] for b in w)


def analyse_instrument(ticker, d, expiry, settings):
    daily, m1, session = d["daily"], d["m1"], d["session_m5"]
    S, close, last_day = d["after_hours"]["last"], daily[-1]["c"], daily[-1]["t"].date()
    out = dict(ticker=ticker, price=S, close=close, previous_close=daily[-2]["c"], change=100 * market.simple_return(close, daily[-2]["c"]),
               high=daily[-1]["h"], low=daily[-1]["l"], premarket=d.get("premarket"), after_hours=d["after_hours"], candles=session)
    days = structure.by_day(m1)
    full = {k: v for k, v in days.items() if len(v) == 390}
    out["sessions"] = len(full)
    # opening behaviour
    ranges, shares, moves = [], {h: [] for h in HOURS}, []
    for v in full.values():
        ranges += [v[0]["h"] - v[0]["l"]] + [market.true_range(b["h"], b["l"], a["c"]) for a, b in zip(v[:29], v[1:30])]
        r = _returns(v)
        for h in HOURS:
            shares[h].append(volatility.opening_share(r, h))
        moves.append(v[59]["c"] / v[0]["o"] - 1)
    oatr = levels.opening_atr(ranges)
    share = {h: median(x) for h, x in shares.items()}
    clock = lambda m: float(np.interp(m, [0, *HOURS, 390], [0, *share.values(), 1]))
    # implied movement: total variance to expiry, less the part expected before the open
    chain = {(1 if k[0] == "C" else -1, float(k[1:])): q for k, q in d["chain"].items()}
    mid = lambda q: (q["bid"] + q["ask"]) / 2
    near = [K for c, K in chain if c > 0 and abs(K - close) < 4 and (-1, K) in chain]
    fwd = median(options.synthetic_forward(mid(chain[1, K]), mid(chain[-1, K]), K, 0, 0) for K in near)
    sds = {k: s for k, q in chain.items() if (s := options.total_sd(mid(q), fwd, k[1], k[0]))}
    atm = min(near, key=lambda K: abs(K - fwd))
    sd = (sds[1, atm] + sds[-1, atm]) / 2
    day_var = sum(math.log(b["c"] / b["o"]) ** 2 for b in daily[1:])
    gap_var = sum(math.log(b["o"] / a["c"]) ** 2 for a, b in zip(daily, daily[1:]))
    rth = day_var / (day_var + gap_var)
    move = {h: volatility.opening_expected_move(S, sd * sd * rth, share[h]) for h in HOURS}
    e30, e60 = move[30], move[60]
    out.update(opening_atr=oatr, move=move, recent_move_60=S * volatility.opening_fallback(moves)[0], atm=atm,
               straddle=volatility.atm_straddle(mid(chain[1, atm]), mid(chain[-1, atm])), regular_share=rth,
               realized_vol=volatility.historical_volatility([math.log(b["c"] / a["c"]) for a, b in zip(daily[-21:], daily[-20:])]))
    # positioning
    rows = [dict(strike=K, cp=c, oi=q["oi"], volume=q["volume"], gamma=q["gamma"], delta=q["delta"], vega=q["vega"], theta=q["theta"]) for (c, K), q in chain.items()]
    cw, pw = d.get("walls") or exposure.walls(rows, S)

    def profile(x):  # gamma repriced at spot x with each contract's own remaining deviation
        g = lambda k: math.exp(-(math.log(x / k[1]) / sds[k] + sds[k] / 2) ** 2 / 2) / (math.sqrt(2 * math.pi) * x * sds[k])
        return sum(k[0] * g(k) * q["oi"] for k, q in chain.items() if k in sds)
    flip = d.get("gamma_flip") or exposure.gamma_flip(profile, S * .97, S * 1.03)
    pick = lambda cp: max((r for r in rows if r["cp"] == cp), key=lambda r: r["oi"])
    totals = d.get("totals", {})
    out.update(call_wall=cw, put_wall=pw, flip=flip, gex={k: v / 1e6 for k, v in exposure.gex_by_strike(rows, S).items()},
               max_pain=d.get("max_pain") or exposure.max_pain(rows), pcr_volume=totals.get("pcr_volume") or exposure.put_call_ratio(rows),
               pcr_oi=totals.get("pcr_oi") or exposure.put_call_ratio(rows, "oi"), oi_call=(pick(1)["strike"], pick(1)["oi"]), oi_put=(pick(-1)["strike"], pick(-1)["oi"]))
    # reference levels
    vw = structure.session_vwap(session)
    lv = {"Session high": daily[-1]["h"], "Session low": daily[-1]["l"], "Session close": close, "VWAP": vw,
          "After-hours high": d["after_hours"]["high"], "After-hours low": d["after_hours"]["low"]}
    pm = d.get("premarket")
    lv.update({"Pre-market high": pm["high"], "Pre-market low": pm["low"]} if pm else d.get("extra_levels", {}))
    lv.update({"High -1 day": daily[-2]["h"], "Low -1 day": daily[-2]["l"], "Close -1 day": daily[-2]["c"],
               "High -3 days": daily[-4]["h"], "Close -3 days": daily[-4]["c"], "High -4 days": daily[-5]["h"]})
    if flip:
        lv["Gamma flip"] = flip
    hi, lo = structure.swings(daily)
    for pts, name in ((hi, "swing high"), (lo, "swing low")):
        for i, x in pts:
            if i >= len(daily) - 60 and abs(x / S - 1) < .03 and all(abs(x - y) > .02 for y in lv.values()):
                lv[f"{daily[i]['t']:%b} {daily[i]['t'].day} {name}"] = x
    lv.update({"Call wall": cw, "Put wall": pw})
    out["levels"] = {k: float(v) for k, v in lv.items()}
    blocks, vals = structure.resample(m1, 5), sorted({round(float(v), 2) for v in lv.values()})
    B = levels.entry_buffer(oatr, d.get("spread", .02))
    IB, chase = levels.invalidation_buffer(B, oatr), levels.maximum_chase(e60)
    out.update(buffer=B, vwap=vw, setups={})
    rng = np.random.default_rng(settings["seed"])
    for side, name in ((1, "CALL"), (-1, "PUT")):
        cand = []
        for k, x in lv.items():
            dist = side * (x - S)
            if (k == "Gamma flip" and side > 0) or not .25 * e30 <= dist <= 2.5 * e30:
                continue
            same = sum(k2 != k and abs(y - x) <= .0012 * S for k2, y in lv.items())
            cand.append([k, float(x), 100 * math.exp(-dist / e30), _reactions(blocks, x, side, .0007 * S), 25 * min(same, 4)])
        top = max([c[3] for c in cand] + [1])
        edge = (max if side > 0 else min)(S, close)
        need = 0 if side > 0 else .25 * e30
        cand = sorted(((c[0], c[1], levels.level_score(c[2], 100 * c[3] / top, c[4])[0]) for c in cand
                       if side * (c[1] - edge) > 0 and side * (c[1] - edge) >= need), key=lambda c: -c[2])
        if not cand:
            continue
        zone, clear, _ = levels.room_rule(round(cand[0][1], 2), vals, side, e60, .0002 * S)
        trig = levels.call_trigger(zone, B) if side > 0 else levels.put_trigger(zone, B)
        ahead = sorted((v for v in vals if side * (v - trig) >= .25 * e30), key=lambda v: side * v)
        t1 = levels.target_1(trig, e60, side, ahead[0] if ahead else None)
        ahead2 = [v for v in ahead if side * (v - t1) >= .25 * e30]
        t2 = levels.target_2(trig, e60, side, ahead2[0] if ahead2 else None)
        behind = sorted((v for v in vals if side * (trig - v) >= oatr), key=lambda v: -side * v)
        stop = levels.invalidation(behind[0] if behind else trig - side * oatr, IB, side)
        u = dict(side=side, name=name, winner=cand[0][0], candidates=cand[:4], zone=zone, clear=clear, trigger=trig,
                 t1=round(t1, 2), t2=round(t2, 2), stop=round(stop, 2), chase=round(chase, 2))
        # option premiums at each point; entry is assumed 15 minutes after the open
        table = []
        for K in range(round(trig) - 2, round(trig) + 3):
            q, s0 = chain.get((side, float(K))), sds.get((side, float(K)))
            if not q or not s0:
                continue
            sp = max(2 * (q["ask"] - q["bid"]), .02)
            val = lambda x, m, iv=1.0: options.value_from_total_sd(x, K, s0 * math.sqrt(rth * max(1 - clock(m), 1e-9)) * iv, side)
            bid = lambda x, m, iv=1.0: options.exit_bid(val(x, m, iv), sp)
            ask = options.reference_ask(val(trig, 15), sp)
            e, b1, b2, bs = ask, bid(u["t1"], 45), bid(u["t2"], 75), bid(u["stop"], 35)
            low = options.reference_ask(min(val(trig, 15, .9), val(trig, 15, 1.1)), sp)
            rest = s0 * math.sqrt(rth * (1 - clock(15)))
            dl = side * options.N.cdf(side * (math.log(trig / K) / rest + rest / 2))
            loss = options.adverse_move(e, bs)
            table.append(dict(strike=K, quote=q, ask=e, spread=sp, relative=sp / (e - sp / 2), delta=dl, tp1=b1, tp2=b2, stop=bs, low=low,
                              maximum=options.maximum_entry(bid(u["t1"], 45, .9), settings["target_return"]),
                              decay=val(trig, 45) - val(trig, 15), r1=options.efficiency(b1 - e, loss) or 0, r2=options.efficiency(b2 - e, loss) or 0))
        if not table:
            continue
        norm = lambda v: [50 if max(v) == min(v) else 100 * (a - min(v)) / (max(v) - min(v)) for a in v]
        parts = zip(norm([-r["relative"] for r in table]), norm([(r["r1"] + r["r2"]) / 2 for r in table]),
                    [100 - min(100, abs(abs(r["delta"]) - .55) / .15 * 50) for r in table],
                    norm([r["decay"] / r["ask"] for r in table]), norm([math.log(r["quote"]["volume"] + 1) for r in table]))
        for r, (a, b, c, e, f) in zip(table, parts):
            r["rank"] = (.25 * a + .25 * b + .15 * c + .10 * e + .05 * f) / .80
        low, high = settings["delta_range"]
        best = max([r for r in table if low <= abs(r["delta"]) <= high] or table, key=lambda r: r["rank"])
        r2 = lambda v: round(v + 1e-9, 2)
        en, st, a, b = r2(best["ask"]), r2(best["stop"]), r2(best["tp1"]), r2(best["tp2"])
        risk = en - st
        paths = probability.simulate(trig, [sd * math.sqrt(rth * (clock(m + 1) - clock(m))) for m in range(15, 75)], settings["paths"], int(rng.integers(1 << 30)))
        u.update(strike=best["strike"], quote=best["quote"], table=table, entry=en, premium_stop=st, premium_t1=a, premium_t2=b, low=r2(best["low"]),
                 maximum=r2(best["maximum"]), usable=best["ask"] <= best["maximum"], r1=(a - en) / risk, r2=(b - en) / risk,
                 dollars=dict(loss=round(100 * risk), t1=round(100 * (a - en)), t2=round(100 * (b - en)), full=round(100 * en)),
                 symbol=occ_symbol(ticker, expiry, name[0], best["strike"]), no_edge_t1=probability.target_first(paths, u["t1"], u["stop"], side),
                 no_edge_t2=probability.target_first(paths, u["t2"], u["stop"], side), break_even=options.break_even_probability(a - en, risk) if a > en else None)
        out["setups"][name] = u
    # structure
    frames = {"1W": structure.weekly(daily), "1D": daily, "1M": m1}
    out["frames"] = {k: structure.read_structure(frames.get(k) or structure.resample(m1, n)) for k, n in FRAMES.items()}
    run, pv, v = [], 0, 0
    for b in session:
        pv, v = pv + b.get("a", (b["h"] + b["l"] + b["c"]) / 3 * b["v"]), v + b["v"]
        run.append(pv / v)
    recent = [b for b in blocks if b["t"].date() in sorted(days)[-3:]]
    hist = [k["v"] for k in daily[-4:-1]]
    c15 = [b for b in structure.resample(m1, 15) if b["t"].date() in sorted(days)[-2:]]
    sh = next((x for i, x in reversed(hi) if x > max(b["h"] for b in daily[i + 1:])), None)
    out.update(running_vwap=run, profile=structure.volume_profile(session), candles15=c15, displacement=max((b["c"] - b["o"] for b in c15), key=abs),
               fvg=structure.fair_value_gaps([b for b in recent if b["t"].date() in sorted(days)[-2:]], .25 * oatr),
               equal_highs=structure.equal_levels(recent, 1, S, .0003 * S), equal_lows=structure.equal_levels(recent, -1, S, .0003 * S),
               week=_last_week(daily, expiry), swing_high=sh, swing_low=lo[-1][1] if lo else None,
               volume_ratio=daily[-1]["v"] / mean(hist), sma={n: mean(b["c"] for b in daily[-n:]) for n in (20, 50, 200) if len(daily) >= n},
               adx=market.adx(*([b[k] for b in daily[-90:]] for k in "hlc")), last_day=last_day)
    return out


def analyse(snapshot, settings=None):
    settings = settings or load_config("settings")
    res = dict(meta=snapshot["meta"], context=snapshot["context"], instruments={}, organisation={}, setups={})
    for u, d in snapshot["instruments"].items():
        r = analyse_instrument(u, d, snapshot["meta"]["expiry"], settings)
        org = decision.organisation(snapshot["context"]["evidence"][u])
        res["instruments"][u], res["organisation"][u] = r, org
        above = r["close"] > r["vwap"]
        for name, s in r["setups"].items():
            sup = decision.support(org["roles"], s["side"])
            agrees = above == (s["side"] > 0)
            gates = decision.check_gates(None, None if agrees else False, s["r1"], s["r2"], settings)
            s.update(support=sup, gates=gates, percent=sup["percent"], grade=decision.grade(s["r1"], s["r2"], s["usable"], sup["percent"], settings["minimum_reward_risk"]),
                     confidence=decision.confidence(sup["percent"], org["coverage"], False))
            res["setups"][u, name] = s
    res["decision"], res["best"] = decision.decide(res["setups"])
    return res
