"""Draw the seven-page report from an analysis. HTML first, then PDF through Chromium."""
import math
from datetime import datetime, timedelta
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

NAVY, INK, GOLD, GRN, RED, AMB, PUR, BLU = "#0D1F36", "#111827", "#CDA349", "#16834B", "#C62828", "#C48110", "#713A91", "#315D8A"
GRY, DGOLD = "#5A6472", "#8A6512"
NAMED = dict(blue=BLU, purple=PUR, green=GRN, red=RED, amber=AMB)
US = ("QQQ", "SPY")
TONE = dict(BULL=GRN, BEAR=RED, RANGE=AMB, NEUTRAL=GRY, POSITIVE=GRN, NEGATIVE=RED, MIXED=AMB, PASS=GRN, FAIL=RED, PENDING=AMB, SWEPT=RED, UNSWEPT=GRN,
            TESTED=AMB, UNTESTED=GRN, DATA=BLU, CALCULATED=BLU, REPORTED=PUR, INTERPRETATION=AMB, DELAYED=AMB, UNAVAILABLE="#6B7280", UNKNOWN="#6B7280")
IST = ZoneInfo("Asia/Kolkata")

f2 = lambda v: f"{v:,.2f}"
mn = lambda s: s.replace("-", "−")
pct = lambda v: mn(f"{v:+.2f}%")
B = lambda t, k: f'<b style="color:{k}">{t}</b>'
h = lambda t: f"<h3>{t}</h3>"


def tag(t):
    k = TONE.get(t, GRY)
    return f'<span class="tag" style="color:{k};border-color:{k}">{t}</span>'


def tbl(head, rows, w=None, cls=""):
    cg = "" if not w else "<colgroup>" + "".join(f'<col style="width:{x}%">' for x in w) + "</colgroup>"
    hd = "" if not head else "<tr>" + "".join(f"<th>{x}</th>" for x in head) + "</tr>"
    return f'<table class="{cls}">{cg}{hd}' + "".join("<tr>" + "".join(x if str(x).startswith("<td") else f"<td>{x}</td>" for x in r) + "</tr>" for r in rows) + "</table>"


# ---- small SVG kit
T = lambda x, y, s, k=INK, sz=10.8, a="start", w=400: f'<text x="{x:.1f}" y="{y:.1f}" fill="{k}" font-size="{sz}" text-anchor="{a}" font-weight="{w}">{s}</text>'
LN = lambda x1, y1, x2, y2, k, w=1, d="": f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{k}" stroke-width="{w}"' + (f' stroke-dasharray="{d}"' if d else "") + "/>"
RC = lambda x, y, w, hh, k, o=1: f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{max(hh, .6):.1f}" fill="{k}" fill-opacity="{o}"/>'
svg = lambda w, hh, b: f'<svg width="{w}" height="{hh}" viewBox="0 0 {w} {hh}">{b}</svg>'


def spread(ys, gap, lo, hi):
    """Move labels apart so that none overlap."""
    ix = sorted(range(len(ys)), key=lambda i: ys[i])
    z = [ys[i] for i in ix]
    for _ in range(400):
        moved = False
        for i in range(len(z) - 1):
            if z[i + 1] - z[i] < gap - .01:
                m = (gap - (z[i + 1] - z[i])) / 2
                z[i], z[i + 1], moved = z[i] - m, z[i + 1] + m, True
        if z and z[0] < lo:
            z[0], moved = lo, True
        if z and z[-1] > hi:
            z[-1], moved = hi, True
        if not moved:
            break
    out = [0] * len(ys)
    for k, i in enumerate(ix):
        out[i] = z[k]
    return out


def step(span):
    return next(s for s in (.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if span / s <= 11)


def candle(x, w, b, Y):
    k = GRN if b["c"] >= b["o"] else RED
    return LN(x, Y(b["h"]), x, Y(b["l"]), k, 1) + RC(x - w * .34, Y(max(b["o"], b["c"])), w * .68, abs(Y(b["o"]) - Y(b["c"])), k)


class Report:
    def __init__(self, r):
        self.r, self.m, self.c = r, r["meta"], r["context"]
        self.I, self.O, self.S = r["instruments"], r["organisation"], r["setups"]
        self.best = r["best"]
        self.b = self.S.get(self.best) if self.best else None

    # ---- shared
    def page(self, n, title, body):
        demo = '<div class="demo">DEMO</div>' if self.m.get("demo") else ""
        foot = f'<b style="color:{RED}">{self.m["mode"]} — every price is invented.</b> Research only — not financial advice.' if self.m.get("demo") else "Prepared by Satender Kumar | OPEN OIS | Institutional Trading Research | Research only — not financial advice."
        return (f'<section class="pg"><div class="hd"><span>{title}</span></div>{demo}<div class="bd">{body}</div><div class="ft"><span>{foot}</span>'
                f'<span>Page {n} of 7</span></div></section>')

    def ist(self, hm):
        a, b = map(int, hm.split(":"))
        d = self.m["session"]
        return f"{datetime(d.year, d.month, d.day, a, b, tzinfo=ZoneInfo('America/New_York')).astimezone(IST):%H:%M}"

    def day(self): return f'{self.m["session"]:%d %b %Y}'

    def html(self):
        css = (Path(__file__).parent / "report.css").read_text(encoding="utf-8")
        pages = "".join(getattr(self, f"p{i}")() for i in range(1, 8))
        return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>OPEN OIS QQQ and SPY Options, {self.day()}</title><style>{css}</style></head><body>{pages}</body></html>'

    # ---- 1 cover
    def p1(self):
        m, I = self.m, self.I
        head = "No setup qualifies. Stand aside." if not self.b else (f'Wait for confirmation. {" ".join(self.best)} is the better setup, but only {"above" if self.b["side"] > 0 else "below"} {f2(self.b["trigger"])}.')
        bars = "".join(RC(i * 16 + 2, 120 - z, 11, z, "#1C3555") + RC(i * 16 + 2, 120 - z, 11, 1.4, GOLD, .55) for i in range(46) for z in [18 + (i % 7) * 7 + (i * 37 % 23) * 1.4])
        toc = "".join(f"<div><b>0{i}</b><span>{t}</span></div>" for i, t in enumerate(("Macro, Calendar &amp; Timeframe Structure", "QQQ &amp; SPY Market Charts, Volume &amp; GEX", "Options Chain, Strike Analysis &amp; Liquidity Register",
                      "Liquidity Maps, Swing Structure &amp; Scenarios", "Price Maps, Order Flow &amp; Positioning", "Trade Execution, Risk/Reward &amp; Final Verdict"), 2))
        ov = "<br>".join(self.c.get("overview") or [f"{u} {f2(I[u]['close'])} ({pct(I[u]['change'])})" for u in US])
        g, cut = m["generated"], m["cutoff"]
        return f'''<section class="pg cv"><div class="b1"><div class="b2"><div class="ins">INSTITUTIONAL TRADING RESEARCH&nbsp; | &nbsp;US EQUITY OPTIONS</div><h1>QQQ &amp; SPY OPTIONS</h1>
<div class="hl">{head}</div><div class="ds">{self.c["summary"]}</div><div class="mode">REPORT MODE: {m["mode"]} &nbsp;·&nbsp; 0DTE</div>
<div class="g2 cvg"><div class="gb"><h4>PREPARED BY</h4><div class="nm">Satender Kumar</div><p>Instruments: QQQ and SPY<br>Classification: Institutional Options Research<br>Strategy: Same-Day Expiration Options<br>Framework: OPEN OIS<br>Market: United States</p></div>
<div class="gb"><h4>DATE &amp; TIME</h4><div class="nm">For {m["session"]:%A %d %B %Y}</div><p>New York: {g:%a %d %b %Y, %H:%M} ET<br>India: {g.astimezone(IST):%a %d %b %Y, %H:%M} IST<br>Data cutoff: {cut:%d %b %Y, %H:%M} ET<br>Options expiration: {m["expiry"]:%d %b %Y}<br>Next update: {m.get("next_update", "not scheduled")}</p></div></div>
<div class="g3 cvg"><div class="gb"><h4>MARKET OVERVIEW</h4><p>{ov}</p></div><div class="gb"><h4>RESEARCH COVERAGE</h4><p>Macro and structure<br>Options and gamma<br>Liquidity and flow<br>Four execution setups</p></div><div class="gb"><h4>REPORT PURPOSE</h4><p>Conditional setups only. Every entry needs live confirmation and a planned stop.</p></div></div>
<div class="sky">{svg(738, 121, bars + LN(0, 120.5, 738, 120.5, GOLD, 1))}<small>Decorative illustration, not market data</small></div><div class="toc">{toc}</div>
<div class="cf">Prepared by Satender Kumar | OPEN OIS | Institutional Trading Research | Research only — not financial advice.<br>Same-day options can lose their full premium. &nbsp; Page 1 of 7</div></div></div></section>'''

    # ---- 2 macro
    def p2(self):
        c = self.c
        cards = '<div class="g4">' + "".join(f'<div class="cd" style="border-top:4px solid {NAMED[k["color"]]}"><h4 style="color:{NAMED[k["color"]]}">{escape(k["title"])}</h4>' + "".join(f'<div class="kv"><span>{a}</span><b>{b}</b></div>' for a, b in k["rows"]) + f'<p>{k["note"]}</p></div>' for k in c["macro"]) + "</div>"
        im = c["intermarket"]
        top, low = max(max(v for _, v in im), .01), max(max(-v for _, v in im), .01)
        sc, x0, b = min(130 / top, 72 / low), 146, ""
        for i, (n, v) in enumerate(im):
            y, k, L = 4 + i * 20, GRN if v >= 0 else RED, abs(v) * sc
            b += T(4, y + 13, escape(n), INK, 11.5) + RC(x0 if v >= 0 else x0 - L, y + 1.5, L, 14, k, .9) + T(x0 + L + 4 if v >= 0 else x0 + 5, y + 13, pct(v), k, 11, w=700)
        chart = svg(322, 6 + 20 * len(im), LN(x0, 0, x0, 2 + 20 * len(im), NAVY) + b)
        cal = tbl(["ET", "IST", "Event", "Fcst", "Prev", "Status", "Impact"], [[a, self.ist(a), e, f, p, B(s, AMB) if s == "Window" else s, i] for a, e, f, p, s, i in c["calendar"]], [9, 9, 30, 12, 14.5, 14.5, 11], "mt")
        fr = "".join(self._frames(u) for u in US)
        feed = tbl(["Source", "Data", "Value", "ET", "Status", "Treatment"], [[*f[:4], tag(f[4]), f[5]] for f in c["feeds"]], [16, 13, 22, 12, 20, 17], "mt")
        rate = c.get("ratings")
        gauges = "".join(self._gauge(u, *rate[u]) for u in US) if rate else "<p>UNAVAILABLE. No rating feed was supplied.</p>"
        return self.page(2, "Macro, Calendar &amp; Timeframe Structure", h("Macro and intermarket snapshot") + cards + f'<div class="g2a"><div>{h("Intermarket change")}{chart}</div><div>{h("US economic calendar, " + self.day())}{cal}<div class="nt" style="margin-top:7px">{c["calendar_note"]}</div></div></div>'
                         + h("Session timeline") + self._timeline() + '<div class="nt">*Provisional default. Mandatory exit: PENDING until the owner sets it. EMAs below use 9 and 21 periods.</div>' + h("Multi-timeframe structure") + f'<div class="g2">{fr}</div><div class="gf"><div>{h("Data-feed check")}{feed}</div><div>{h("Daily technical rating")}<div style="display:flex;justify-content:space-between">{gauges}</div></div></div>')

    def _frames(self, u):
        F = self.I[u]["frames"]
        n = lambda v, d=2: "n/a" if v is None else f"{v:.{d}f}"
        rows = [[f"<b>{k}</b>", tag(v["bias"]), v["swing"], v["event"], v["ema"], n(v["rsi"], 0), n(v["low"]), n(v["high"])] for k, v in F.items()]
        return f'<div><div class="th">{u} — {sum(v["bias"] == "BULL" for v in F.values())} of 8 timeframes bullish</div>' + tbl(["TF", "Bias", "Swings", "Break", "EMAs", "RSI", "Low", "High"], rows, [9, 18, 13, 18, 11, 8, 12, 12], "mt") + "</div>"

    @staticmethod
    def _gauge(u, v, label):
        b, r, cx, cy = "", 44, 62, 56
        for i, k in enumerate((RED, "#E28A8A", "#C9CED8", "#86C3A1", GRN)):
            a0, a1 = math.pi - i * math.pi / 5, math.pi - (i + 1) * math.pi / 5 + .03
            b += f'<path d="M{cx + r * math.cos(a0):.1f} {cy - r * math.sin(a0):.1f} A{r} {r} 0 0 1 {cx + r * math.cos(a1):.1f} {cy - r * math.sin(a1):.1f}" stroke="{k}" stroke-width="10" fill="none"/>'
        a = math.pi * (1 - (v + 1) / 2)
        return svg(124, 92, b + LN(cx, cy, cx + 34 * math.cos(a), cy - 34 * math.sin(a), NAVY, 2.5) + f'<circle cx="{cx}" cy="{cy}" r="4" fill="{NAVY}"/>' + T(cx, 73, f"{u}: {label}", INK, 11.5, "middle", 700) + T(cx, 87, f"{v:+.2f} on −1 to +1", GRY, 10.8, "middle"))

    def _timeline(self):
        w, t0, t1 = 738, 4, 16.5
        X = lambda t: 14 + (t - t0) / (t1 - t0) * (w - 28)
        b = "".join(RC(X(a), 34, X(z) - X(a), 18, k, o) for a, z, k, o in ((4, 9.5, "#9AA6B8", .35), (9.5, 11, GRN, .75), (11, 11.5, AMB, .7), (11.5, 16, "#9AA6B8", .6)))
        b += T(X(6.7), 47, "Pre-market", INK, 11, "middle", 700) + T(X(13.7), 47, "Regular session, outside the entry window", INK, 11, "middle")
        marks = [(4, "04:00", "04:00", 0, "start", 0), (9.5, "09:30 Open", "09:30", 0, "end", 0), (11, "11:00 Entry cutoff*", "11:00", 0, "middle", -6), (11.5, "11:30 Setup expires", "11:30", 0, "start", 22), (16, "16:00 Close", "16:00", 0, "end", 0)]
        ev = self.c.get("event_in_window")
        if ev:
            hh, mm = map(int, ev.split(":"))
            t = hh + mm / 60
            p = (datetime(2000, 1, 1, hh, mm) - timedelta(minutes=5)).strftime("%H:%M")
            b += RC(X(t - 1 / 12), 34, X(t) - X(t - 1 / 12), 18, RED, .9)
            marks.append((t - 1 / 12, f"Event pause {p}–{ev}", p, 1, "start", 0))
        for t, l, et, up, a, dx in marks:
            x = X(t)
            b += LN(x, 28 if up else 34, x, 34 if up else 58, NAVY)
            y = (12, 24) if up else (71, 84)
            b += T(x + dx, y[0], l, INK, 10.8, a, 700) + T(x + dx, y[1], self.ist(et) + " IST", GRY, 10.8, a)
        return svg(w, 92, b)

    # ---- 3 charts
    CW, PL, PR = 363, 34, 86

    def p3(self):
        def col(u):
            i = self.I[u]
            pm = i["premarket"]
            pt = f'<b>{f2(pm["last"])}</b>' if pm else "<b>UNAVAILABLE</b>"
            bi = i["frames"]["1D"]["bias"]
            card = (f'<div class="pc"><div><span class="sy">{u}</span><span class="px">{f2(i["close"])}</span>{B(pct(i["change"]), GRN if i["change"] >= 0 else RED)}</div><div class="pk"><span>Prev close <b>{f2(i["previous_close"])}</b></span><span>Latest <b>{f2(i["price"])}</b></span>'
                    f'<span>High / low <b>{i["high"]:.2f} / {i["low"]:.2f}</b></span><span>Daily bias {B(bi, TONE.get(bi, GRY))}</span><span>Pre-market {pt}</span><span>Session {i["last_day"]:%d %b %Y}</span></div></div>')
            return f'<div>{card}<div class="ct">{u} 5-minute candles, last session (ET)</div>{self._candles(u)}<div class="ct">{u} volume per 5 minutes, shares</div>{self._volume(u)}<div class="ct">{u} net gamma exposure by strike, $M per 1% move</div>{self._gex(u)}</div>'
        q, s = self.I["QQQ"], self.I["SPY"]
        strong = "QQQ" if q["change"] > s["change"] else "SPY"
        cell = lambda f: [f(q), f(s)]
        side = lambda u: max((x for k, x in self.S.items() if k[0] == u), key=lambda x: (x["percent"] or 0), default=None)
        pref = lambda u: B(side(u)["name"] + ", if confirmed", GRN if side(u)["side"] > 0 else RED) if side(u) and side(u)["percent"] >= 40 else B("None", AMB)
        rows = [["Relative strength"] + [pct(self.I[u]["change"]) + (", stronger" if u == strong else "") for u in US], ["Close against VWAP"] + cell(lambda i: B(("Above " if i["close"] > i["vwap"] else "Below ") + f2(i["vwap"]), GRN if i["close"] > i["vwap"] else RED)),
                ["Opening range", "PENDING", "PENDING"], ["Volume against 3 prior days"] + cell(lambda i: f'{100 * i["volume_ratio"]:.0f}%'),
                ["Gamma"] + cell(lambda i: "Flip not found" if not i["flip"] else "Above flip: smaller swings likely" if i["price"] > i["flip"] else "Below flip: larger swings possible"), ["Preference"] + [pref(u) for u in US]]
        note = '<div class="nt" style="margin:4px 0"><b>GEX method:</b> gamma × open interest × 100 × price² × 1%, one expiry only. It assumes calls are positive and puts negative. This is a MODEL ESTIMATE, not observed dealer inventory. Volume colours show candle direction, not buying or selling.</div>'
        return self.page(3, "QQQ &amp; SPY — Market Charts, Volume &amp; Gamma Exposure", f'<div class="g2 mid">{col("QQQ")}{col("SPY")}</div>' + note + h("Side-by-side summary") + tbl(["Metric", "QQQ", "SPY"], rows, [24, 38, 38]))

    def _candles(self, u):
        i, H = self.I[u], 286
        c, PL, w = i["candles"], self.PL, self.CW - self.PL - self.PR
        n, st = len(c), i["setups"]
        lv = [("High", i["high"], GRY), ("P.close", i["previous_close"], BLU), ("VWAP", i["vwap"], BLU)]
        for nm, k, x in (("CALL", GRN, "C"), ("PUT", RED, "P")):
            if nm in st:
                lv += [(nm, st[nm]["trigger"], k), (f"TP1 {x}", st[nm]["t1"], k), (f"TP2 {x}", st[nm]["t2"], k)]
        near = 1.3 * (i["high"] - i["low"])
        lv = [z for z in lv if i["low"] - near <= z[1] <= i["high"] + near]
        v = [b["l"] for b in c] + [b["h"] for b in c] + [z[1] for z in lv]
        lo, hi = min(v), max(v)
        lo, hi = lo - (hi - lo) * .03, hi + (hi - lo) * .03
        Y = lambda p: 8 + (hi - p) / (hi - lo) * (H - 28)
        s, b = step(hi - lo), ""
        t = math.ceil(lo / s) * s
        while t < hi:
            b += LN(PL, Y(t), PL + w, Y(t), "#E7EAF0", .8) + T(PL - 4, Y(t) + 4, f"{t:g}", GRY, 10.7, "end")
            t += s
        for (l, p, k), y in zip(lv, spread([Y(p) + 3.7 for _, p, _ in lv], 12.5, 12, H - 20)):
            b += ("" if l == "VWAP" else LN(PL, Y(p), PL + w, Y(p), k, 1.1, "5 3")) + LN(PL + w, Y(p), PL + w + 6, y - 3.7, k, .8) + T(PL + w + 7, y, f"{l} {p:.2f}", k, 10.7, w=700)
        X = lambda j: PL + (j + .5) * w / n
        b += "".join(candle(X(j), w / n, z, Y) for j, z in enumerate(c))
        b += '<polyline points="' + " ".join(f"{X(j):.1f},{Y(p):.1f}" for j, p in enumerate(i["running_vwap"])) + f'" fill="none" stroke="{BLU}" stroke-width="1.6"/>'
        b += "".join(T(X(j), H - 5, f'{c[j]["t"]:%H:%M}', GRY, 10.7, "middle") for j in range(0, n - 2, max(6, math.ceil(n / 7 / 6) * 6)))
        return svg(self.CW, H, b)

    def _volume(self, u):
        c, H, PL, w = self.I[u]["candles"], 92, self.PL, self.CW - self.PL - self.PR
        n, mx = len(c), max(b["v"] for b in c)
        av, Y = sum(z["v"] for z in c) / n, lambda v: H - 4 - v / mx * (H - 16)
        b = "".join(RC(PL + (i + .16) * w / n, Y(z["v"]), w / n * .68, H - 4 - Y(z["v"]), GRN if z["c"] >= z["o"] else RED, .85) for i, z in enumerate(c))
        ys = spread([Y(mx) + 4, Y(av) + 4], 13, 12, H - 6)
        return svg(self.CW, H, b + LN(PL, H - 4, PL + w, H - 4, NAVY, .8) + LN(PL, Y(av), PL + w, Y(av), PUR, 1.1, "4 3") + T(PL - 4, Y(mx) + 6, f"{mx / 1e6:.1f}M", GRY, 10.7, "end") + T(PL - 4, H - 4, "0", GRY, 10.7, "end")
                   + T(PL + w + 7, ys[0], f"Max {mx / 1e6:.2f}M", GRY, 10.7) + T(PL + w + 7, ys[1], f"Avg {av / 1e6:.2f}M", PUR, 10.7, w=700))

    def _gex(self, u):
        i, H, L = self.I[u], 196, 40
        S, w = i["price"], self.CW - L - 4
        g = [(k, v) for k, v in i["gex"].items() if abs(k - S) <= 13]
        d, n = dict(g), len(g)
        mx = max(max(v for _, v in g), .001)
        mi = min(min(v for _, v in g), -mx * .12)
        Y, X = lambda v: 26 + (mx - v) / (mx - mi) * (H - 48), lambda k: L + (k - g[0][0] + .5) * w / n
        s, b = step((mx - mi) * 2), ""
        t = math.ceil(mi / s) * s
        while t <= mx:
            b += LN(L, Y(t), L + w, Y(t), "#E7EAF0", .8) + T(L - 4, Y(t) + 4, mn(f"{t:g}"), GRY, 10.7, "end")
            t += s
        b += "".join(RC(X(k) - w / n * .38, Y(max(v, 0)), w / n * .76, abs(Y(v) - Y(0)), GRN if v > 0 else RED, .88) for k, v in g) + LN(L, Y(0), L + w, Y(0), NAVY, 1.2)
        b += "".join(T(X(k), H - 5, f"{k:.0f}", INK, 10.7, "middle") for k, _ in g if k % 5 == 0)
        b += LN(X(S), 16, X(S), H - 20, GOLD, 2) + T(X(S), 12, f"Price {S:.2f}", DGOLD, 10.8, "middle", 700)
        halo = lambda s_: s_.replace("<text ", '<text paint-order="stroke" stroke="#fff" stroke-width="3" ')
        if i["flip"] and i["flip"] > g[0][0]:
            b += LN(X(i["flip"]), 60, X(i["flip"]), H - 20, PUR, 1.4, "4 3") + halo(T(X(i["flip"]), 56, f'Flip {i["flip"]:.2f}', PUR, 10.7, "middle", 700))
        if i["call_wall"] in d:
            left = X(i["call_wall"]) > self.CW / 2
            b += halo(T(X(i["call_wall"]) + (-9 if left else 9), Y(d[i["call_wall"]]) + 10, f'Call wall {i["call_wall"]:g}', GRN, 10.7, "end" if left else "start", 700))
        return svg(self.CW, H, b)

    # ---- 4 chain
    def p4(self):
        quotes = f'{self.m["quote_time"]:%d %b %H:%M} ET'
        sel = []
        for (u, n), s in self.S.items():
            q = s["quote"]
            md = (q["bid"] + q["ask"]) / 2
            sel.append([B(f'{u} {n} {s["strike"]}', GRN if s["side"] > 0 else RED), f'<span class="mono">{s["symbol"]}</span>', f'{f2(q["bid"])} / {f2(q["ask"])}', f"{md:.3f}", f'{100 * (q["ask"] - q["bid"]) / md:.1f}%', mn(f'{q["delta"]:.2f}'), f'{q["gamma"]:.3f}', mn(f'{q["theta"]:.2f}'), f'{q["vega"]:.2f}', f'{q["iv"]:.1f}%', f'{q["volume"]:,}', f'{q["oi"]:,}'])
        I = [self.I[u] for u in US]
        k = lambda n: [str(i["setups"][n]["strike"]) if n in i["setups"] else "None" for i in I]
        g = lambda f: [f(i) for i in I]
        pos = [["At-the-money strike"] + g(lambda i: f'{i["atm"]:g}'), ["Selected CALL"] + k("CALL"), ["Selected PUT"] + k("PUT"), ["Largest call OI"] + g(lambda i: f'{i["oi_call"][0]:g} ({i["oi_call"][1]:,})'), ["Largest put OI"] + g(lambda i: f'{i["oi_put"][0]:g} ({i["oi_put"][1]:,})'),
               ["Call wall (est.)"] + g(lambda i: f'{i["call_wall"]:g}'), ["Put wall (est.)"] + g(lambda i: f'{i["put_wall"]:g}'), ["Gamma flip (est.)"] + g(lambda i: f2(i["flip"]) if i["flip"] else "Not found"), ["Max pain (calc.)"] + g(lambda i: f'{i["max_pain"]:g}'),
               ["Put/call, volume"] + g(lambda i: f'{i["pcr_volume"]:.2f}'), ["Put/call, OI"] + g(lambda i: f'{i["pcr_oi"]:.2f}'), ["Straddle, to expiry"] + g(lambda i: f'±{i["straddle"]:.2f}'), ["60-min move (est.)"] + g(lambda i: f'±{i["move"][60]:.2f}')]
        lq = [self._liquidity(i) for i in I]
        reg = [[a[0], a[1], tag(a[2]), b[1], tag(b[2])] for a, b in zip(*lq)]
        key = f'<div class="nt"><span class="sw" style="background:#D5EEDF"></span>Selected call <span class="sw" style="background:#F8D9D9"></span>Selected put <span class="sw" style="background:#FAEFCF"></span>At the money &nbsp; {B("Purple", PUR)}: largest in table. Not executable prices.</div>'
        return self.page(4, "Options Chain, Strike Analysis &amp; Liquidity Register", self._chain("QQQ", quotes) + '<div style="height:7px"></div>' + self._chain("SPY", quotes) + key + h("Selected contracts")
                         + tbl(["Contract", "Symbol", "Bid / ask", "Mid", "Spread", "Δ", "Γ", "Θ/day", "Vega", "IV", "Volume", "OI"], sel, [13, 18, 11, 6, 6.5, 6, 6, 7, 5.5, 6, 8, 7], "ch tt")
                         + f'<div class="g45"><div>{h("Strike and positioning")}{tbl(["Metric", "QQQ", "SPY"], pos, [42, 28, 30], "mt")}</div><div>{h("Liquidity register")}{tbl(["Liquidity type", "QQQ", "Status", "SPY", "Status"], reg, [29, 17, 17, 20, 17], "mt")}</div></div><div class="nt">One expiry only. Liquidity levels are read from price, not from observed resting orders.</div>')

    def _chain(self, u, quotes):
        i = self.I[u]
        ch = self.r["snapshot"]["instruments"][u]["chain"]
        ck, pk = (i["setups"].get(n, {}).get("strike") for n in ("CALL", "PUT"))
        atm = round(i["price"])
        lo = min([atm - 4] + [k for k in (ck, pk) if k and atm - k <= 8])
        Ks = [k for k in range(lo, lo + 9) if f"C{k}" in ch and f"P{k}" in ch]
        top = {(s, f): max(ch[f"{s}{k}"][f] for k in Ks) for s in "CP" for f in ("volume", "oi")}
        rows = []
        for K in Ks:
            c, p = ch[f"C{K}"], ch[f"P{K}"]
            cs, ps = "background:#D5EEDF;font-weight:700" if K == ck else "", "background:#F8D9D9;font-weight:700" if K == pk else ""
            ks = ("background:#FAEFCF;" if K == atm else "") + "font-weight:700;" + (f"outline:2px solid {NAVY};outline-offset:-2px;" if K in (ck, pk) else "")
            td = lambda v, s: f'<td class="r" style="{s}">{v}</td>'
            big = lambda q, side, f, s: td(B(f"{q[f]:,}", PUR) if q[f] == top[side, f] else f"{q[f]:,}", s)
            rows.append([big(c, "C", "oi", cs), big(c, "C", "volume", cs), td(f'{c["delta"]:.2f}', cs), td(f2(c["bid"]), cs), td(f2(c["ask"]), cs), f'<td class="c" style="{ks}">{K}</td>',
                         td(f2(p["bid"]), ps), td(f2(p["ask"]), ps), td(mn(f'{p["delta"]:.2f}'), ps), big(p, "P", "volume", ps), big(p, "P", "oi", ps)])
        return f'<div class="th">{u} — {self.m["expiry"]:%d %b %Y} expiry, quotes {quotes}</div>' + tbl(["Call OI", "Call vol", "Call Δ", "Call bid", "Call ask", "STRIKE", "Put bid", "Put ask", "Put Δ", "Put vol", "Put OI"], rows, cls="ch")

    @staticmethod
    def _liquidity(i):
        eq = lambda v: ("None found", "UNKNOWN") if not v else (f2(v[0]), "SWEPT" if v[1] else "UNSWEPT")
        pm = i["premarket"]
        after = [i["after_hours"]] + ([pm] if pm else [])  # what has traded since the last close
        up = lambda x: "SWEPT" if any(a["high"] > x + .005 for a in after) else "UNSWEPT"
        dn = lambda x: "SWEPT" if any(a["low"] < x - .005 for a in after) else "UNSWEPT"
        sh = (f2(i["swing_high"]), "UNSWEPT") if i["swing_high"] else ("None", "UNKNOWN")
        return [("Previous-day high", f2(i["high"]), up(i["high"])), ("Previous-day low", f2(i["low"]), dn(i["low"])), ("Previous-week high", f2(i["week"][0]), up(i["week"][0])), ("Previous-week low", f2(i["week"][1]), dn(i["week"][1])),
                ("Pre-market high / low", f'{pm["high"]:.2f}/{pm["low"]:.2f}' if pm else "Pending", "TESTED" if pm else "UNKNOWN"), ("Opening range H / L", "Pending", "UNKNOWN"), ("Equal highs", *eq(i["equal_highs"])), ("Equal lows", *eq(i["equal_lows"])),
                ("Major swing high", *sh), ("Major swing low", f2(i["swing_low"]) if i["swing_low"] else "None", "UNSWEPT" if i["swing_low"] else "UNKNOWN"), ("Buy-side liquidity", f'&gt; {f2(i["high"])}', up(i["high"])), ("Sell-side liquidity", f'&lt; {f2(i["low"])}', dn(i["low"])),
                ("Key option strike", f'{i["atm"]:g}', "TESTED")]

    # ---- 5 scenarios
    def p5(self):
        def panel(u):
            st = self.I[u]["setups"]
            return f'<div class="pn"><div class="th">{u} liquidity and swing structure</div><div class="sr">{self._scenario(u)}<div>' + "".join(self._steps(u, n) for n in ("CALL", "PUT") if n in st) + "</div></div></div>"
        ev = {1: [], -1: []}
        for u in US:
            i = self.I[u]
            a = i["close"] > i["vwap"]
            ev[1 if a else -1].append((u, f'Closed {"above" if a else "below"} VWAP {f2(i["vwap"])}', "CALCULATED"))
            if 200 in i["sma"]:
                a = i["close"] > i["sma"][200]
                ev[1 if a else -1].append((u, f'Closed {"above" if a else "below"} its 200-day average', "CALCULATED"))
        ev[-1] += [tuple(x) for x in self.c["bearish"]]
        ev[1] += [tuple(x) for x in self.c["bullish"]]
        lst = lambda L: "".join(f'<div class="ev"><b>{a}</b><span>{b}</span>{tag(c)}</div>' for a, b, c in L[:5])
        un = self.c["unconfirmed"]
        half = (len(un) + 1) // 2
        ul = lambda L: "<ul>" + "".join(f"<li>{x}</li>" for x in L) + "</ul>"
        return self.page(5, "Liquidity Maps, Swing Structure &amp; Conditional Scenarios", panel("QQQ") + panel("SPY") + '<div class="nt c"><b>CONDITIONAL SCENARIO — NOT ACTUAL CANDLES OR A FORECASTED PRICE PATH.</b> Amber band: no-trade area between triggers.</div>'
                         + f'<div class="g2"><div class="cd" style="border-top:4px solid {RED}"><h4 style="color:{RED}">BEARISH EVIDENCE</h4>{lst(ev[-1])}</div><div class="cd" style="border-top:4px solid {GRN}"><h4 style="color:{GRN}">BULLISH EVIDENCE</h4>{lst(ev[1])}</div></div>'
                         + f'<div class="cd" style="border:1.6px solid {AMB};margin-top:7px"><h4 style="color:{AMB}">NOT YET CONFIRMED</h4><div class="g2 li">{ul(un[:half])}{ul(un[half:])}</div></div>')

    def _steps(self, u, n):
        s = self.I[u]["setups"][n]
        up, k = s["side"] > 0, GRN if s["side"] > 0 else RED
        L = [f'Reference {f2(self.I[u]["price"])}', f'{"Break" if up else "Drop"} through {f2(s["zone"])}', "1-minute close confirms", f'Entry {"at or above" if up else "at or below"} {f2(s["trigger"])}', f'TP1 {f2(s["t1"])}', f'TP2 {f2(s["t2"])}', f'Invalid {"below" if up else "above"} {f2(s["stop"])}']
        return f'<div class="sc" style="border-left:4px solid {k}"><h4 style="color:{k}">{"BULLISH / CALL" if up else "BEARISH / PUT"}</h4><ol>' + "".join(f"<li>{a}</li>" for a in L) + "</ol></div>"

    def _scenario(self, u):
        i, W, H, R, xa = self.I[u], 500, 338, 108, 170
        st, S, bars = i["setups"], i["price"], i["candles15"][-22:]
        lv = [("Price", S, DGOLD)]
        for n, k in (("CALL", GRN), ("PUT", RED)):
            if n in st:
                s = st[n]
                lv += [(f"{n} entry", s["trigger"], k), ("TP1", s["t1"], k), ("TP2", s["t2"], k), (f"{n.title()} inv.", s["stop"], AMB)]
        lv += [(n, v, GRY) for n, v in (("High", i["high"]), ("Low", i["low"])) if min(x[1] for x in lv) - 1 <= v <= max(x[1] for x in lv) + 1 and all(abs(v - x[1]) > .02 for x in lv)]
        lo, hi = min(v for _, v, _ in lv), max(v for _, v, _ in lv)
        lo, hi = lo - (hi - lo) * .05, hi + (hi - lo) * .05
        Y, xe = lambda v: 8 + (hi - v) / (hi - lo) * (H - 34), W - R
        mk = "".join(f'<marker id="{u}{n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="{k}"/></marker>' for n, k in (("g", GRN), ("r", RED), ("a", AMB)))
        b = f'<defs>{mk}<clipPath id="cp{u}"><rect x="0" y="6" width="{xa}" height="{H - 32}"/></clipPath></defs>'
        if len(st) == 2:
            b += RC(0, Y(st["CALL"]["trigger"]), xe, Y(st["PUT"]["trigger"]) - Y(st["CALL"]["trigger"]), "#F6E3B4", .35)
        s_, t = step(hi - lo), 0
        t = math.ceil(lo / s_) * s_
        while t < hi:
            b += LN(0, Y(t), xe, Y(t), "#E3E7EE", .7) + T(1, Y(t) - 2, f"{t:g}", "#7A8494", 10.7)
            t += s_
        for (l, v, k), y in zip(lv, spread([Y(v) + 3.7 for _, v, _ in lv], 12.4, 12, H - 28)):
            p = l == "Price"
            b += LN(0 if p else xa, Y(v), xe, Y(v), GOLD if p else k, 1.8 if p else .9, "" if p else "4 3") + LN(xe, Y(v), xe + 6, y - 3.7, k, .8) + T(xe + 7, y, f"{l} {v:.2f}", k, 10.7, w=700)
        sp = (xa - 24) / len(bars)
        b += f'<g clip-path="url(#cp{u})">' + "".join(candle(22 + (j + .5) * sp, sp, z, Y) for j, z in enumerate(bars)) + "</g>" + LN(xa, 4, xa, H - 26, NAVY, 1, "2 3")
        dot = lambda x, y, n, k: f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.6" fill="{k}" stroke="#fff" stroke-width="1"/>' + T(x, y + 3.8, str(n), "#fff", 10.8, "middle", 700)
        w = xe - xa
        for n, k, m in (("CALL", GRN, "g"), ("PUT", RED, "r")):
            if n not in st:
                continue
            s, sd = st[n], st[n]["side"]
            pts = [(xa + 8, S), (xa + .20 * w, s["trigger"] + sd * .035 * (hi - lo)), (xa + .36 * w, s["trigger"] - sd * .02 * (hi - lo)), (xa + .52 * w, s["trigger"]), (xa + .74 * w, s["t1"]), (xa + .93 * w, s["t2"])]
            e = (pts[3][0] + 14, s["stop"])
            b += '<polyline points="' + " ".join(f"{x:.1f},{Y(v):.1f}" for x, v in pts) + f'" fill="none" stroke="{k}" stroke-width="2.2" marker-end="url(#{u}{m})"/><path d="M{pts[3][0]:.1f} {Y(s["trigger"]):.1f}L{e[0]:.1f} {Y(e[1]):.1f}" stroke="{AMB}" stroke-width="1.6" stroke-dasharray="4 3"/>'
            b += "".join(dot(x, Y(v), j, k) for j, (x, v) in enumerate(pts[1:], 2)) + dot(e[0], Y(e[1]), 7, AMB)
        return svg(W, H, b + dot(xa + 8, Y(S), 1, DGOLD) + T(22, H - 10, "Past 15-min candles", GRY, 10.7) + T(xa + 6, H - 10, "Conditional sequence, not a forecast", GRY, 10.7))

    # ---- 6 maps
    def p6(self):
        q, s = self.I["QQQ"], self.I["SPY"]
        reg = []
        for u in US:
            for n, x in self.I[u]["setups"].items():
                up = x["side"] > 0
                reg += [[u, f2(x["zone"]), "Resistance" if up else "Support", x["winner"] if x["zone"] == round(x["candidates"][0][1], 2) else "Edge of zone", self._touched(u, x["zone"])]]
            reg += [[u, f'{self.I[u]["call_wall"]:g}', "Options", "Call wall", self._touched(u, self.I[u]["call_wall"])], [u, f'{self.I[u]["put_wall"]:g}', "Options", "Put wall", self._touched(u, self.I[u]["put_wall"])]]
        w = lambda v: tag("UNAVAILABLE" if v is None else "POSITIVE" if v >= 20 else "NEGATIVE" if v <= -20 else "MIXED")
        A = [self.O[u]["analysts"] for u in US]
        av = lambda a, *c: (lambda z: sum(z) / len(z) if z else None)([a[k][0] for k in c if a[k][0] is not None])
        conf = [[n] + [w(av(a, *c)) for a in A] for n, c in (("Macro", ("A01", "A02")), ("Cross-asset", ("A03",)), ("Options chain", ("A04",)), ("Gamma", ("A05",)), ("Volatility", ("A06",)), ("Market structure", ("A07",)), ("Order flow", ("A08",)), ("Strategy", ("A09",)))]
        vp = lambda k: [f'{i["profile"][k]:.2f}' for i in (q, s)]
        two = lambda f: [f(q), f(s)]
        card = lambda t, k, rows, n: f'<div class="cd" style="border-top:4px solid {k}"><h4 style="color:{k}">{t}</h4>' + tbl(["", "QQQ", "SPY"], rows, [44, 28, 28], "sm") + f"<p>{n}</p></div>"
        fl = self.c["flow"]
        cards = '<div class="g3">' + card("ORDER FLOW &amp; DEPTH", BLU, [["Net flow (est.)", fl["QQQ"], fl["SPY"]], ["Volume delta", "n/a", "n/a"], ["Absorption", "n/a", "n/a"], ["Market depth", "n/a", "n/a"]], "Shown only when a real feed supplies it.") + card("VOLUME PROFILE &amp; VWAP", PUR, [["Peak (POC)", *vp("poc")], ["Value high", *vp("vah")], ["Value low", *vp("val")], ["Low node", *vp("lvn")], ["Session VWAP"] + two(lambda i: f2(i["vwap"]))], "Estimated from 5-minute bars.") + card("OPTIONS &amp; GAMMA", GOLD, [["Call / put wall"] + two(lambda i: f'{i["call_wall"]:g} / {i["put_wall"]:g}'), ["Gamma flip"] + two(lambda i: f2(i["flip"]) if i["flip"] else "None"), ["Max pain"] + two(lambda i: f'{i["max_pain"]:g}'), ["20-day realized"] + two(lambda i: f'{100 * i["realized_vol"]:.1f}%')], "Walls and flip are model estimates.") + "</div>"
        gp = lambda i: (lambda z: f"{z[-1][0]} {z[-1][1]:.2f}–{z[-1][2]:.2f}" if z else "None open")(i["fvg"])
        sw = lambda i: (lambda z: "Equal highs " + f2(z[0]) if z and z[1] else "None found")(i["equal_highs"])
        rg = lambda i: (i["swing_low"] or i["low"], i["high"])
        pd = lambda i: B("Premium", RED) if i["price"] > sum(rg(i)) / 2 else B("Discount", GRN)
        ict = [["BOS (4H)"] + two(lambda i: i["frames"]["4H"]["event"]) + ["Close beyond last swing"], ["CHoCH / MSS (15M)"] + two(lambda i: i["frames"]["15M"]["event"]) + ["Needs follow-through"], ["Displacement (15M)"] + two(lambda i: mn(f'{i["displacement"]:+.2f}')) + ["Largest body, two sessions"],
               ["Fair value gap (5M)"] + two(gp) + ["Open at the last close"], ["Order block", "Not assessed", "Not assessed", "Interpretation only"], ["Liquidity sweep"] + two(sw) + ["Price traded above"], ["Dealing range"] + two(lambda i: f"{rg(i)[0]:.2f}–{rg(i)[1]:.2f}") + ["Last swing low to high"], ["Premium / discount"] + two(pd) + ["Against the midpoint"]]
        return self.page(6, "Price Maps, Order Flow &amp; Positioning", f'<div class="g2">{self._ladder("QQQ")}{self._ladder("SPY")}</div><div class="g2"><div>{h("Price-level register")}{tbl(["ETF", "Level", "Class", "Source", "Status"], reg, [11, 16, 20, 31, 22])}</div><div>{h("Confluence")}{tbl(["Factor", "QQQ", "SPY"], conf, [36, 32, 32])}</div></div>'
                         + h("Order flow, volume profile and positioning") + cards + h("ICT / SMC assessment") + tbl(["Concept", "QQQ", "SPY", "Confirmation"], ict, [20, 26, 26, 28]))

    def _touched(self, u, x): return tag("TESTED" if any(b["l"] <= x <= b["h"] for b in self.I[u]["candles"]) else "UNTESTED")

    def _ladder(self, u):
        i, W, H = self.I[u], 355, 294
        S, st = i["price"], i["setups"]
        L = [("Session high", i["high"], RED), ("Session low", i["low"], GRN)]
        for n, k in (("CALL", GRN), ("PUT", RED)):
            if n in st:
                L += [(f"{n} trigger", st[n]["trigger"], k), (f"{n.title()} TP1", st[n]["t1"], k), (f"{n.title()} TP2", st[n]["t2"], k)]
        lo, hi = min(v for _, v, _ in L), max(v for _, v, _ in L)
        extra = [("VWAP", i["vwap"], BLU), ("Volume peak", i["profile"]["poc"], BLU), ("Call wall", i["call_wall"], PUR), ("Put wall", i["put_wall"], PUR), ("Max pain", i["max_pain"], PUR), ("Prev close", i["previous_close"], GRY)] + ([("Gamma flip", i["flip"], PUR)] if i["flip"] else []) + [(f"SMA {n}", v, BLU) for n, v in i["sma"].items()]
        pad = (hi - lo) * .12
        R = [("Price", S, DGOLD)] + [x for x in extra if lo - pad <= x[1] <= hi + pad]
        off = ", ".join(f"{n.lower()} {v:g}" for n, v, k in extra if k == PUR and not lo - pad <= v <= hi + pad)
        al = [v for _, v, _ in L + R]
        lo, hi = min(al), max(al)
        lo, hi = lo - (hi - lo) * .05, hi + (hi - lo) * .05
        Y, x0, x1 = lambda v: 8 + (hi - v) / (hi - lo) * (H - 34), 128, 232
        b = RC(x0, 8, x1 - x0, H - 34, "#F8F9FB") + LN(x0, 8, x0, H - 26, NAVY) + LN(x1, 8, x1, H - 26, NAVY)
        s = step(hi - lo)
        t = math.ceil(lo / s) * s
        while t < hi:
            if all(abs(Y(v) - Y(t)) > 8 for v in al):
                b += T((x0 + x1) / 2, Y(t) + 4, f"{t:g}", "#6B7484", 10.7, "middle")
            t += s
        for side, left in ((L, 1), (R, 0)):
            for (n, v, k), y in zip(side, spread([Y(v) + 3.7 for _, v, _ in side], 14, 12, H - 28)):
                p = n == "Price"
                b += LN(x0, Y(v), x1, Y(v), GOLD if p else k, 2.6 if p else 1.3, "" if p or left else "4 3")
                b += LN(x0, Y(v), x0 - 8, y - 3.7, k, .8) + T(x0 - 10, y, f"{n} {v:.2f}", k, 11, "end", 700) if left else LN(x1, Y(v), x1 + 8, y - 3.7, k, .8) + T(x1 + 10, y, f"{n} {v:.2f}", k, 11, w=700)
        return f'<div class="pn"><div class="th">{u} price ladder</div>' + svg(W, H, b + (T((x0 + x1) / 2, H - 8, "Off scale: " + off, PUR, 10.8, "middle", 700) if off else "")) + "</div>"

    # ---- 7 execution
    def p7(self):
        d, b = self.r["decision"], self.b
        dec = f'<div class="dc"><div class="dm"><small>OVERALL SYSTEM DECISION</small><b>{d}</b></div>' + "".join(f"<div><small>{a}</small><b>{x}</b></div>" for a, x in (("Preferred", " ".join(self.best) if b else "None"), ("Risk approval", B("NOT YET", AMB)), ("Grade", b["grade"] if b else "D"), ("Confidence", B(b["confidence"].split()[0] if b else "NONE", AMB)), ("Edge", "NOT ESTABLISHED"))) + "</div>"

        def verdict(u):
            g = {n: s for n, s in self.I[u]["setups"].items()}
            p = [n for n in g if (u, n) == self.best]
            a = f'{p[0]} preferred. Needs a move through {f2(g[p[0]]["trigger"])}.' if p else "Neither side is preferred."
            bad = [n for n, s in g.items() if not s["usable"]]
            return f'{B("WAIT", AMB)}. {a}' + (f' {" and ".join(bad)}: estimated premium is above its maximum.' if bad else "")
        boxes = "".join(f'<div class="bx"><div class="bh">{u} — price {f2(self.I[u]["price"])}</div><div class="g2x">' + "".join(self._side(u, n) for n in ("CALL", "PUT")) + f'</div><div class="vd"><b>{u} VERDICT:</b> {verdict(u)}</div></div>' for u in US)
        names = dict(session="Permitted session", etf_quote="Fresh ETF quote", option_quote="Fresh option quote", trigger="Trigger candle closed", structure="VWAP and structure", spread="Spread within limit", event="Event window clear", premium="Ask within maximum", tp2="TP2 at least 1.3R", tp1="TP1 at least 1.3R", risk_budget="Your risk budget")
        pick = {u: max((s for k, s in self.S.items() if k[0] == u), key=lambda s: ((u, s["name"]) == self.best, s["percent"] or 0), default=None) for u in US}
        gates = tbl(["Gate"] + [f'{u} {pick[u]["name"]}' if pick[u] else u for u in US], [[t] + [tag(pick[u]["gates"][k]) if pick[u] else "None" for u in US] for k, t in names.items()], [42, 29, 29])
        rows = [["Best setup", "None qualifies"]] if not b else [["Best setup", f'<b>{" ".join(self.best)} {b["strike"]}</b>, only {"above" if b["side"] > 0 else "below"} {f2(b["trigger"])}'], ["Reason", f'{b["support"]["agree"]} of {b["support"]["valid"]} roles agree; {"clear" if b["clear"] else "limited"} room to TP1'], ["Needs", f'1-minute close, live ask at or below {f2(b["maximum"])}'], ["Invalid", f'{self.best[0]} {f2(b["stop"])}'],
                 ["Entry cutoff", f'11:00 ET / {self.ist("11:00")} IST (provisional)'], ["Exit", f'Expires 11:30 ET / {self.ist("11:30")} IST; mandatory exit PENDING'], ["Main risk", self.c["main_risk"]]]
        edge = f' With no market direction, a simulation reaches TP1 before invalidation {100 * b["no_edge_t1"]:.0f}% of the time. Break-even needs about {100 * b["break_even"]:.0f}%.' if b and b["break_even"] else ""
        fin = f'<div class="cd" style="border:2px solid {NAVY};height:100%;box-sizing:border-box"><h4>FINAL MANAGER VERDICT</h4>{tbl(None, rows, [24, 76], "sm")}<p><b>QUANTITATIVE EDGE NOT ESTABLISHED.</b>{edge}</p></div>'
        return self.page(7, "Trade Execution, Risk/Reward &amp; Final Verdict", dec + boxes + f'<div class="g2 last"><div>{gates}</div><div>{fin}</div></div><div class="nt">Premiums are MODEL ESTIMATES per share for a trigger near 09:45 ET. Dollars are gross, per 100-share contract; costs not verified. Role support is not a win probability. Stops can slip. Same-day options can lose their full premium.</div>')

    def _side(self, u, n):
        s = self.I[u]["setups"].get(n)
        if not s:
            return f'<div class="ex"><div class="eh" style="background:{GRY}"><span>{u} {n}</span><span>NO LEVEL</span></div><p style="padding:8px">No eligible level was found.</p></div>'
        up, k, d, sp = s["side"] > 0, GRN if s["side"] > 0 else RED, s["dollars"], s["support"]
        z = sorted((s["trigger"], s["trigger"] + s["side"] * s["chase"]))
        r = 19
        c = 2 * math.pi * r
        donut = svg(50, 50, f'<circle cx="25" cy="25" r="{r}" fill="none" stroke="#E1E5EC" stroke-width="7"/><circle cx="25" cy="25" r="{r}" fill="none" stroke="{k}" stroke-width="7" stroke-dasharray="{c * sp["agree"] / max(sp["valid"], 1):.1f} {c:.1f}" transform="rotate(-90 25 25)"/>' + T(25, 29, f'{sp["agree"]}/{sp["valid"]}', INK, 12, "middle", 700))
        rr = lambda e: f'{(s["premium_t1"] - e) / (e - s["premium_stop"]):.2f} / {(s["premium_t2"] - e) / (e - s["premium_stop"]):.2f}'
        fill = f'R at TP1 / TP2 if filled at {f2(s["low"])}: <b>{rr(s["low"])}</b>; at {f2(s["maximum"])}: <b>{rr(s["maximum"])}</b>.' if s["usable"] else f'<b>Not usable yet:</b> the estimated entry is above the {f2(s["maximum"])} maximum.'
        zone = f'{f2(s["low"])}–{f2(s["maximum"])}' if s["usable"] else B(f'above max {f2(s["maximum"])}', RED)
        money = lambda v: mn(f"{'+' if v >= 0 else '-'}${abs(v)}")
        return f'''<div class="ex"><div class="eh" style="background:{k}"><span>{u} {n}{" — PREFERRED" if (u, n) == self.best else ""}</span><span>Grade {s["grade"]} · CONDITIONAL</span></div>
<div class="er"><span class="mono">{s["symbol"]}</span><span>Strike <b>{s["strike"]}</b> · {self.day()}</span></div>
<div class="et"><span>{u} price trigger<b style="color:{k}">{"≥" if up else "≤"} {f2(s["trigger"])}</b></span><span>{u} entry zone<b>{z[0]:.2f}–{z[1]:.2f}</b></span><span>{u} invalidation<b style="color:{RED}">{f2(s["stop"])}</b></span></div>
<div class="en"><div><small style="white-space:nowrap">OPTION ENTRY PREMIUM (EST.)</small><div class="ep">{f2(s["entry"])}</div><small>Zone {zone}</small></div><div class="do">{donut}<small>{sp["agree"]} for, {sp["neutral"]} neutral, {sp["against"]} against<br><b>{s["confidence"]}</b></small></div></div>
<div class="b3"><div style="border-color:{RED};color:{RED}"><small>STOP-LOSS prem.</small><b>{f2(s["premium_stop"])}</b><small>{money(-d["loss"])}</small></div><div style="border-color:{GRN};color:{GRN}"><small>TP1 prem.</small><b>{f2(s["premium_t1"])}</b><small>{money(d["t1"])} · {s["r1"]:.2f}R</small></div><div style="border-color:{GRN};color:{GRN}"><small>TP2 prem.</small><b>{f2(s["premium_t2"])}</b><small>{money(d["t2"])} · {s["r2"]:.2f}R</small></div></div>
<div class="fl">{fill} Full premium at risk ${d["full"]}.</div></div>'''


def to_html(result): return Report(result).html()


def to_pdf(html, path, browser=None):
    """Needs `pip install playwright` and a Chromium or Chrome browser. Returns the free space per page in pixels."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=browser) if browser else p.chromium.launch()
        g = b.new_page(viewport=dict(width=794, height=1123))
        g.set_content(html)
        g.wait_for_timeout(300)
        room = g.evaluate("()=>[...document.querySelectorAll('.pg')].map(p=>Math.round((p.querySelector('.ft')||p.querySelector('.cf')).getBoundingClientRect().top-(p.querySelector('.bd')||p.querySelector('.toc')).getBoundingClientRect().bottom))")
        g.pdf(path=str(path), format="A4", print_background=True, prefer_css_page_size=True)
        b.close()
    return room
