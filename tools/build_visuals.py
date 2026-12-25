"""Draw docs/images/*.svg from config/*.json and from the package itself.

Run from the repository root:  python tools/build_visuals.py
"""
import json
import sys
from collections import Counter
from html import escape
from pathlib import Path
from textwrap import wrap

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from open_ois import load_config, options  # noqa: E402
from open_ois.demo_data import demo_snapshot  # noqa: E402
from open_ois.pipeline import analyse  # noqa: E402

S, MODULES, FORMULAS = load_config("system"), load_config("modules")["modules"], load_config("formula_registry")["formulas"]
OUT = ROOT / "docs" / "images"
FONT = "Inter, Segoe UI, Helvetica, Arial, sans-serif"
PAPER, INK, MUTED, LINE, WHITE, NAVY, PALE, GOLD = "#fbfbfd", "#16203a", "#56607a", "#d5dae6", "#ffffff", "#0d1f36", "#c3cce2", "#cda349"
COLOR = dict(blue="#2f5be0", purple="#6d38d6", teal="#23796f", orange="#b4610f", indigo="#312e81", slate="#4a5670", green="#23803d", red="#bd2c2c")
TINT = dict(blue="#eaf0ff", purple="#f2ecff", teal="#e6f4f2", orange="#fdf1e3", indigo="#ebebfa", slate="#eef1f6", green="#e7f5ea", red="#fdecec")
COPYRIGHT = "© 2026 Satender Kumar · QQQ & SPY Options Intelligence · All rights reserved"
STATUS = dict(code=("green", "Tested code"), agent=("blue", "AI agent step"), partial=("orange", "Partly built"), designed=("slate", "Designed only"))


class Svg:
    FOOT = 26

    def __init__(self, name, w, h, title, desc, dark=False):
        h += self.FOOT
        self.name, self.dark, self.w, self.h = name, dark, w, h
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d" font-family="{FONT}">',
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>',
            "<style>.flow{animation:f 1.1s linear infinite}@keyframes f{to{stroke-dashoffset:-16}}@media (prefers-reduced-motion:reduce){.flow{display:none}}</style>",
            f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{MUTED}"/></marker></defs>',
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{NAVY if dark else PAPER}" stroke="{NAVY if dark else LINE}"/>']

    def rect(self, x, y, w, h, fill=WHITE, stroke=LINE, rx=10, sw=1.5):
        self.parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def text(self, x, y, s, size=15, fill=INK, weight=400, anchor="start"):
        self.parts.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>')

    def lines(self, x, y, s, chars, size=14, fill=MUTED, step=19, weight=400, anchor="start"):
        for i, line in enumerate(wrap(s, chars)):
            self.text(x, y + i * step, line, size, fill, weight, anchor)

    def head(self, title, sub):
        self.text(32, 46, title, 25, INK, 750)
        self.text(32, 74, sub, 15, MUTED)

    def line(self, d, color=MUTED, sw=1.8, dash=None, fill="none"):
        self.parts.append(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else "") + ' stroke-linejoin="round"/>')

    def arrow(self, d):
        self.parts.append(f'<path d="{d}" fill="none" stroke="{MUTED}" stroke-width="1.8" marker-end="url(#a)"/>')
        self.parts.append(f'<path class="flow" d="{d}" fill="none" stroke="#f0a030" stroke-width="2.6" stroke-dasharray="5 11" stroke-linecap="round"/>')

    def status(self, x, y, key):
        color, label = STATUS[key]
        self.rect(x, y, 24 + len(label) * 7.2, 24, TINT[color], COLOR[color], 12, 1)
        self.text(x + 12, y + 16.5, label, 12.5, COLOR[color], 700)

    def save(self):
        self.text(self.w / 2, self.h - 11, COPYRIGHT, 12, PALE if self.dark else MUTED, 400, "middle")
        (OUT / f"{self.name}.svg").write_text("\n".join(self.parts) + "\n</svg>\n", encoding="utf-8")


def dashboard():
    v = Svg("00-dashboard", 1000, 520, "QQQ and SPY Options Intelligence at a glance", "Key counts and the flow from market data to a conditional plan.", True)
    v.rect(14, 14, 972, 500, NAVY, GOLD, 10, 1.2)
    v.text(48, 66, "OPEN OIS · V1.0 · BY SATENDER KUMAR", 14, GOLD, 700)
    v.text(48, 118, "QQQ & SPY Options Intelligence", 43, WHITE, 750)
    v.text(48, 152, "Same-day options research: checked data, tested formulas, clear conditions.", 18, PALE)
    tiles = [(len(MODULES), "research modules"), (len(FORMULAS), "tested formulas"), (9, "analysts"), (3, "managers"), (len(S["gates"]), "entry checks"), (len(S["pages"]), "report pages")]
    for i, (n, t) in enumerate(tiles):
        x = 48 + i * 152
        v.rect(x, 186, 142, 100, "#152c4b", "#2c4a75")
        v.text(x + 71, 236, n, 36, GOLD, 750, "middle")
        v.text(x + 71, 266, t, 14, PALE, 500, "middle")
    flow = [("DATA", "Moomoo, TradingView,", "IBKR, read-only"), ("CHECKS", "Age, gaps, volume,", "crossed quotes"), ("FORMULAS", "VWAP, Greeks, GEX,", "expected move"), ("SCORE", "9 analysts, 3 desks,", "one CEO score"), ("PLAN", "Trigger, premium,", "targets, stop")]
    for i, (a, b, c) in enumerate(flow):
        x = 48 + i * 183
        v.rect(x, 322, 166, 96, WHITE, GOLD)
        v.text(x + 83, 350, a, 16, INK, 750, "middle")
        v.text(x + 83, 375, b, 13, MUTED, 400, "middle")
        v.text(x + 83, 394, c, 13, MUTED, 400, "middle")
        if i < 4:
            v.arrow(f"M{x + 166} 370H{x + 182}")
    v.rect(48, 440, 898, 52, "#2a2412", GOLD)
    v.text(497, 472, "WAIT FOR CONFIRMATION and NO TRADE are valid answers. It never places an order.", 16, "#f4e3b8", 650, "middle")
    v.save()


def architecture():
    n, step = len(S["layers"]), 80
    v = Svg("01-architecture", 1000, 110 + n * step, "The twelve layers", "Twelve layers from the owner to the learning loop, each with its build status.")
    v.head("The whole system in twelve layers", "Evidence moves down. The label on the right shows what is really built.")
    hues = ["indigo", "blue", "blue", "teal", "teal", "purple", "purple", "orange", "red", "indigo", "green", "slate"]
    for i, (l, c) in enumerate(zip(S["layers"], hues)):
        y = 96 + i * step
        v.rect(32, y, 760, 62, WHITE, COLOR[c])
        v.rect(32, y, 62, 62, COLOR[c], COLOR[c])
        v.text(63, y + 38, l["id"][1:], 21, WHITE, 750, "middle")
        v.text(112, y + 27, l["name"], 17, INK, 700)
        v.text(112, y + 48, l["job"], 14, MUTED)
        v.text(776, y + 27, "in: " + l["input"], 12.5, MUTED, 400, "end")
        v.text(776, y + 48, "out: " + l["output"], 12.5, COLOR[c], 650, "end")
        v.status(812, y + 19, l["status"])
        if i < n - 1:
            v.arrow(f"M412 {y + 62}V{y + step - 1}")
    v.save()


def session():
    v = Svg("02-session", 1000, 420, "A trading day", "Timeline in New York and India time, from the 09:10 start to the 16:00 close.")
    v.head("One trading day, in New York and India time", "Winter times shown. In US summer time, India is 9 h 30 min ahead instead of 10 h 30 min.")
    pts = [("09:10", "19:40", "Collect", "Pull fresh prices, chains, news", "blue"), ("09:22", "19:52", "Deliver", "Send the seven pages", "purple"), ("09:30", "20:00", "Open", "Watch only; no guess entry", "green"),
           ("11:00", "21:30", "Entry cutoff", "No new entry after this", "orange"), ("11:30", "22:00", "Plan expires", "Untriggered plans end", "red"), ("16:00", "02:30 +1", "Close", "Contracts expire; score results", "slate")]
    v.line("M60 190H940", LINE, 8)
    v.line("M378 190H660", COLOR["green"], 8)
    v.text(519, 172, "ENTRY WINDOW", 13, COLOR["green"], 750, "middle")
    for i, (et, ist, a, b, c) in enumerate(pts):
        x = 32 + i * 158
        m = x + 73
        v.parts.append(f'<circle cx="{m}" cy="190" r="10" fill="{COLOR[c]}" stroke="{WHITE}" stroke-width="3"/>')
        v.text(m, 128, et + " ET", 16, INK, 750, "middle")
        v.text(m, 149, ist + " IST", 13, MUTED, 400, "middle")
        v.rect(x, 216, 146, 104, TINT[c], COLOR[c])
        v.text(m, 243, a, 15.5, COLOR[c], 750, "middle")
        v.lines(m, 267, b, 18, 13, INK, 18, 400, "middle")
    v.rect(32, 342, 936, 54, TINT["orange"], COLOR["orange"])
    v.text(500, 365, "The cutoff, the expiry and every limit are PROVISIONAL settings, not tested rules.", 14.5, INK, 650, "middle")
    v.text(500, 385, "The mandatory exit time is still PENDING. The 09:10 start is a target, not a running schedule.", 14, MUTED, 400, "middle")
    v.save()


def data():
    v = Svg("03-data", 1000, 560, "How market data is collected and checked", "Four sources feed one adapter, then checks, then one clean snapshot.")
    v.head("Three feeds, one checked snapshot", "The AI agent calls the connectors. Python never holds a login.")
    for i, (c, k) in enumerate(zip(S["connectors"], ("blue", "teal", "purple", "slate"))):
        y = 100 + i * 108
        v.rect(32, y, 356, 96, WHITE, COLOR[k])
        v.rect(32, y, 7, 96, COLOR[k], COLOR[k], 3)
        v.text(54, y + 28, c["name"], 17, INK, 700)
        v.text(374, y + 28, c["role"].upper(), 12, COLOR[k], 750, "end")
        v.lines(54, y + 52, c["gives"], 48, 13)
        v.arrow(f"M388 {y + 48}H428V310H444")
    v.rect(446, 250, 150, 120, TINT["teal"], COLOR["teal"])
    v.text(521, 290, "ADAPTERS", 16, COLOR["teal"], 750, "middle")
    v.lines(521, 316, "One time zone, one shape", 16, 14, INK, 19, 400, "middle")
    v.arrow("M596 310H630")
    checks = ["Time order and gaps", "High and low make sense", "Bid is below ask", "Quote is not old", "Greeks are possible", "Two sources agree", "Volume covers the full market"]
    v.rect(632, 130, 336, 300, NAVY, NAVY)
    v.text(800, 160, "CHECKS BEFORE ANY FORMULA", 15, WHITE, 750, "middle")
    for i, c in enumerate(checks):
        v.text(656, 194 + i * 32, "✓", 16, "#7fd6c8", 750)
        v.text(684, 194 + i * 32, c, 15, WHITE)
    v.rect(632, 446, 336, 78, TINT["red"], COLOR["red"])
    v.text(800, 476, "Missing stays missing", 16, COLOR["red"], 750, "middle")
    v.text(800, 500, "Marked UNAVAILABLE. Never filled in.", 14, COLOR["red"], 400, "middle")
    v.save()


def engines():
    groups = Counter(f["group"] for f in FORMULAS)
    v = Svg("04-engines", 1000, 400, "Ten formula groups", "The 131 formulas in ten groups with counts.")
    v.head(f"{len(FORMULAS)} formulas in ten groups", "Each one is a Python function with a known-answer test. Every number is calculated once.")
    hint = ["Returns, gaps, spreads", "Pricing and first Greeks", "Vanna, GEX, walls, max pain", "Realised, implied, opening", "Touch, target first, calibration", "VWAP, ATR, RSI, ADX, depth", "Buffer, trigger, TP1, TP2", "Entry, maximum, reward/risk", "Do two sources agree?", "Scores and forecast errors"]
    for i, ((g, n), h) in enumerate(zip(groups.items(), hint)):
        x, y, c = 32 + (i % 5) * 190, 100 + (i // 5) * 146, ("blue", "purple", "teal", "orange", "indigo", "teal", "green", "orange", "slate", "purple")[i]
        v.rect(x, y, 176, 132, TINT[c], COLOR[c])
        v.text(x + 14, y + 40, n, 28, COLOR[c], 750)
        v.lines(x + 14, y + 66, g, 20, 14, INK, 18, 700)
        v.lines(x + 14, y + 104, h, 25, 12, MUTED, 16)
    v.save()


def organization():
    v = Svg("05-organization", 1000, 640, "Nine analysts, three managers, one CEO score", "Nine analysts feed three managers, whose scores combine into one CEO score. The owner decides.")
    v.head("Nine analysts, three managers, one CEO score", "Roles in one structured review. They are not nine separate people or running AI agents.")
    for i, (m, c) in enumerate(zip(S["managers"], ("blue", "purple", "teal"))):
        x = 32 + i * 318
        v.rect(x, 100, 300, 270, TINT[c], COLOR[c])
        for j, a in enumerate(a for a in S["analysts"] if a["manager"] == m["id"]):
            y = 112 + j * 84
            v.rect(x + 12, y, 276, 76)
            v.text(x + 24, y + 25, f"{a['id']} {a['name']}", 14, INK, 700)
            v.lines(x + 24, y + 45, a["question"], 34, 13, MUTED, 17)
            v.text(x + 278, y + 66, f"{a['weight']:.0%}", 13, COLOR[c], 750, "end")
        v.arrow(f"M{x + 150} 370V398")
        v.rect(x, 400, 300, 62, TINT["orange"], COLOR["orange"])
        v.text(x + 150, 426, f"{m['id']} {m['name']}", 15, COLOR["orange"], 750, "middle")
        v.text(x + 150, 448, m["formula"], 12.5, INK, 400, "middle")
        v.arrow(f"M{x + 150} 462V490")
    v.rect(32, 492, 936, 60, COLOR["indigo"], COLOR["indigo"])
    v.text(500, 517, f"CEO SCORE = {S['ceo']}", 17, WHITE, 700, "middle")
    v.text(500, 539, "60+ strong bias · 30 to 59 conditional bias · below 30 wait · weights change with the type of day", 13.5, "#dbdaf8", 400, "middle")
    v.arrow("M500 552V576")
    v.rect(32, 578, 936, 44, NAVY, GOLD)
    v.text(500, 606, "SATENDER KUMAR · OWNER · makes every trading decision", 15.5, WHITE, 700, "middle")
    v.save()


def gates():
    v = Svg("06-gates", 1000, 580, "The entry gates", "Eleven checks between a plan and an entry signal. Nine must pass and two are advice.")
    v.head("Eleven checks before a plan becomes a signal", "Nine are required. The two in amber are shown as advice.")
    for i, g in enumerate(S["gates"]):
        x, y, adv = 32 + (i % 4) * 238, 100 + (i // 4) * 116, g["id"] in ("tp1", "risk_budget")
        v.rect(x, y, 222, 102, TINT["orange"] if adv else WHITE, COLOR["orange"] if adv else COLOR["blue"])
        v.text(x + 16, y + 30, f"{i + 1}. {g['name']}", 15, COLOR["orange"] if adv else INK, 700)
        v.lines(x + 16, y + 55, g["pass"], 27)
    for x, w, c, a, b in ((32, 300, "green", "All nine pass", "One named setup, such as SPY CALL"), (350, 300, "orange", "One is still pending", "WAIT FOR CONFIRMATION"), (668, 300, "red", "One fails", "NO TRADE")):
        v.rect(x, 462, w, 86, TINT[c], COLOR[c])
        v.text(x + w / 2, 497, a, 17, COLOR[c], 750, "middle")
        v.text(x + w / 2, 523, b, 14, INK, 400, "middle")
    v.save()


def entry(r):
    s = r["setups"][r["best"]]
    v = Svg("07-entry", 1000, 536, "How one trade plan is calculated", "An invented SPY call showing the reference level, trigger, targets and stop on a price scale.")
    v.head("How one plan is calculated", f"Invented example: {' '.join(r['best'])} {s['strike']}. All levels come from the code in this repository.")
    pts = [("Target 2", s["t2"], "green", s["premium_t2"]), ("Target 1", s["t1"], "green", s["premium_t1"]), ("Trigger", s["trigger"], "blue", s["entry"]), ("Level", s["zone"], "slate", None), ("Stop level", s["stop"], "red", s["premium_stop"])]
    lo, hi = min(p[1] for p in pts), max(p[1] for p in pts)
    Y = lambda p: 130 + (hi - p) / (hi - lo) * 320
    v.text(46, 108, "ETF PRICE", 13, MUTED, 750)
    v.text(424, 108, "OPTION PREMIUM (ESTIMATE)", 13, MUTED, 750, "end")
    last = 0
    for name, p, c, prem in pts:
        y = Y(p)
        t = max(y + 5, last + 20)
        last = t
        v.line(f"M190 {y}H300", COLOR[c], 3)
        v.text(46, t, name, 14, COLOR[c], 700)
        v.text(182, t, f"{p:.2f}", 15, INK, 700, "end")
        if prem:
            v.text(424, t, f"${prem:.2f}", 16, COLOR[c], 750, "end")
    steps = [("Pick the level", "Nearness 40%, past reactions 35%, other evidence 25%"), ("Add a buffer", "Largest of 2 ticks, half the spread, 20% of opening ATR"), ("Set the targets", "Half and all of the expected 60-minute move, or the next barrier"),
             ("Set the stop level", "Behind real structure, plus its own buffer"), ("Reprice the option", "Same contract at each price, with time and volatility changes"), ("Cap the premium", "The most you can pay and still allow a 20% gain at target 1")]
    for i, (a, b) in enumerate(steps):
        y = 96 + i * 67
        v.rect(452, y, 516, 57)
        v.rect(452, y, 40, 57, COLOR["blue"], COLOR["blue"])
        v.text(472, y + 35, i + 1, 18, WHITE, 750, "middle")
        v.text(508, y + 23, a, 15, INK, 700)
        v.text(508, y + 44, b, 13, MUTED)
    v.text(500, 522, "The 20% target gain is a provisional setting. No win rate has been proven.", 14, COLOR["orange"], 650, "middle")
    v.save()


def monitor():
    v = Svg("08-monitor", 1000, 470, "Monitor states", "The ten states a published plan can pass through.")
    v.head("What happens after a plan is published", "The monitor reads finished one-minute bars and reports. It never sends an order.")
    pos = dict(PUBLISHED=(32, 120, "slate"), MONITORING=(222, 120, "blue"), TRIGGERED=(412, 120, "purple"), TRACKING=(602, 120, "purple"), TARGET_1_REACHED=(792, 120, "green"),
               WATCH=(222, 270, "orange"), EXPIRED=(32, 270, "slate"), UNVERIFIED=(412, 270, "orange"), INVALIDATED=(602, 270, "red"), TARGET_2_REACHED=(792, 270, "green"))
    text = {s["id"]: s["meaning"] for s in S["states"]}
    for k, (x, y, c) in pos.items():
        v.rect(x, y, 176, 96, TINT[c], COLOR[c])
        v.text(x + 88, y + 30, k.replace("_", " "), 13.5, COLOR[c], 750, "middle")
        v.lines(x + 88, y + 55, text[k], 22, 13, INK, 18, 400, "middle")
    for d in ("M208 168H220", "M398 168H410", "M588 168H600", "M778 168H790", "M290 216V268", "M330 270V218", "M222 206L190 268", "M690 216V268", "M880 216V268", "M650 216L570 268", "M390 206L430 268"):
        v.arrow(d)
    v.rect(32, 392, 936, 54, TINT["orange"], COLOR["orange"])
    v.text(500, 425, "Tested by replaying saved bars. No live price feed is attached, so nothing is watching the market now.", 15, INK, 650, "middle")
    v.save()


def modules():
    groups, count = {}, Counter(m["status"] for m in MODULES)
    for m in MODULES:
        groups.setdefault(m["group"], []).append(m)
    v = Svg("09-modules", 1000, 590, "120 research modules", "Each square is one module, coloured by build status.")
    v.head("120 modules, one square each", "Amber means the formula works, but its data, fitting or live feed is still missing.")
    for i, (g, ms) in enumerate(groups.items()):
        y = 102 + i * 43
        v.text(32, y + 22, g, 14.5, INK, 650)
        for j, m in enumerate(ms):
            c = STATUS[m["status"]][0]
            v.rect(300 + j * 33, y, 29, 32, COLOR[c] if c != "slate" else "#aeb6c6", WHITE, 5, 1)
            v.text(314.5 + j * 33, y + 21, m["id"][1:].lstrip("0") or "0", 11, WHITE if c != "slate" else INK, 700, "middle")
    for i, k in enumerate(("code", "partial", "agent", "designed")):
        c, label = STATUS[k]
        v.rect(32 + i * 238, 540, 222, 36, TINT[c], COLOR[c])
        v.text(143 + i * 238, 563, f"{count[k]} · {label}", 15, COLOR[c], 750, "middle")
    v.save()


def file_map():
    v = Svg("10-file-map", 1000, 470, "File map", "The main folders and what is inside each one.")
    v.head("Where everything is", "Start at the README, then open the folder you need.")
    v.rect(380, 96, 240, 50, NAVY, GOLD)
    v.text(500, 128, "README.md", 18, WHITE, 750, "middle")
    cards = [("open_ois/", "The working Python package: formulas, plan, monitor, report", "green"), ("prompts/", "Master prompt v4.1 and the two original specifications", "purple"), ("config/", "Settings, layers, 120 modules, 131 formulas", "teal"), ("docs/", "Eight guides, reference tables, pictures, dashboard", "blue"),
             ("docs/sample-report/", "Seven sample pages and the PDF", "orange"), ("examples/", "Invented context for the demo", "slate"), ("tests/", "Checks for maths, rules, files and links", "red"), ("tools/", "Rebuilds the pictures and reference pages", "indigo")]
    v.line("M500 146V168", LINE, 2)
    for i, (a, b, c) in enumerate(cards):
        x, y = 32 + (i % 4) * 238, 170 + (i // 4) * 140
        v.rect(x, y, 222, 124, TINT[c], COLOR[c])
        v.text(x + 14, y + 32, a, 15, COLOR[c], 750)
        v.lines(x + 14, y + 58, b, 28, 13.5, INK, 19)
    v.save()


def pricing(r):
    v = Svg("11-pricing", 1000, 700, "Pricing, Greeks, GEX and expected move", "Four charts computed by the package from invented inputs.")
    v.head("What the maths looks like", "Four charts drawn by the package itself, from invented prices.")
    o = r["instruments"]["SPY"]
    S0, K, vol = 100, 100, .15

    def frame(i, title, note):
        x, y = 32 + (i % 2) * 476, 96 + (i // 2) * 298
        v.rect(x, y, 460, 284)
        v.text(x + 18, y + 28, title, 16, INK, 700)
        v.text(x + 18, y + 49, note, 13, MUTED)
        return x + 50, y + 70, 390, 172
    xs = [99 + i * .02 for i in range(101)]

    def curve(i, title, note, series, fmt, labels):
        x, y, w, h = frame(i, title, note)
        top = max(max(s[1]) for s in series) * 1.08
        for t in (0, .5, 1):
            v.line(f"M{x} {y + h * (1 - t):.1f}H{x + w}", LINE, 1)
            v.text(x - 6, y + h * (1 - t) + 4, fmt.format(top * t), 11.5, MUTED, 400, "end")
        for name, ys, c in series:
            v.line("M" + "L".join(f"{x + w * j / (len(ys) - 1):.1f} {y + h * (1 - q / top):.1f}" for j, q in enumerate(ys)), COLOR[c], 2.6)
        for j, l in enumerate(labels):
            v.text(x + w * j / (len(labels) - 1), y + h + 19, l, 11.5, MUTED, 400, "middle")
        for j, (name, _, c) in enumerate(series):
            v.text(x + 12 + j * 118, y + 14, name, 12.5, COLOR[c], 700)
    T = lambda h: h / (24 * 365)
    curve(0, "A $100 call loses value through the day", "Premium against ETF price, 15% volatility", [(n, [options.european_call(p, K, T(h), .04, 0, vol) for p in xs], c) for n, h, c in (("6 h left", 6, "blue"), ("2 h left", 2, "purple"), ("15 min left", .25, "red"))], "{:.2f}", ["99", "99.5", "100", "100.5", "101"])
    curve(1, "Gamma grows as expiry gets closer", "Gamma of the same call", [(n, [options.gamma(p, K, T(h), .04, 0, vol) for p in xs], c) for n, h, c in (("6 h left", 6, "blue"), ("2 h left", 2, "purple"), ("30 min left", .5, "red"))], "{:.2f}", ["99", "99.5", "100", "100.5", "101"])
    x, y, w, h = frame(2, "Net gamma exposure by strike", "Invented SPY chain, $ millions per 1% move. A model, not dealer data.")
    g = {k: q for k, q in o["gex"].items() if abs(k - o["price"]) <= 8}
    top, low = max(g.values()), min(0, min(g.values()))
    Y = lambda q: y + h * (top - q) / (top - low)
    for j, (k, q) in enumerate(sorted(g.items())):
        bx = x + w * (j + .15) / len(g)
        v.rect(bx, min(Y(q), Y(0)), w * .7 / len(g), max(abs(Y(q) - Y(0)), .6), COLOR["green" if q > 0 else "red"], "none", 1, 0)
        if j % 3 == 0:
            v.text(bx + w * .35 / len(g), y + h + 19, f"{k:g}", 11.5, MUTED, 400, "middle")
    v.line(f"M{x} {Y(0):.1f}H{x + w}", INK, 1)
    v.text(x - 6, y + 8, f"{top:.0f}", 11.5, MUTED, 400, "end")
    v.text(x - 6, Y(0) + 4, "0", 11.5, MUTED, 400, "end")
    x, y, w, h = frame(3, "How far could price move after the open?", "Invented SPY, one expected move in dollars")
    top = max(o["move"].values()) * 1.15
    for j, (k, q) in enumerate(o["move"].items()):
        bx = x + w * (j + .2) / 5
        v.rect(bx, y + h * (1 - q / top), w * .12, h * q / top, COLOR["teal"], COLOR["teal"], 3, 0)
        v.text(bx + w * .06, y + h * (1 - q / top) - 7, f"±{q:.2f}", 13, COLOR["teal"], 750, "middle")
        v.text(bx + w * .06, y + h + 19, f"{k} min", 12, MUTED, 400, "middle")
    v.save()


def readiness():
    v = Svg("12-readiness", 1000, 530, "What is built and what is not", "Three columns: working code, AI agent steps and designed only.")
    v.head("What is real today", "Three honest columns. Nothing in the last one exists yet.")
    cols = [("WORKING CODE", "green", ["131 formulas", "Data checks and adapters", "Levels, triggers, targets, stop", "Premium and maximum entry", "Nine-to-three-to-one score maths", "Gates and one final decision", "Monitor rules on saved bars", "Seven-page PDF report"]),
            ("AI AGENT, ONE RUN AT A TIME", "blue", ["Calls Moomoo, TradingView, IBKR", "Reads news, calendar and rates", "Scores each analyst's evidence", "Writes the short notes", "Needs an AI app with connectors", "Run once, for 28 Dec 2026"]),
            ("DESIGNED ONLY", "slate", ["Automatic data collector", "Live price feed and alerts", "Daily 09:10 ET schedule", "Nine separate AI agents", "Database and result history", "Calibrated win probability", "Volatility surface, flow, depth", "Cloud deployment"])]
    for i, (t, c, items) in enumerate(cols):
        x = 32 + i * 318
        v.rect(x, 100, 300, 330, TINT[c], COLOR[c])
        v.text(x + 150, 130, t, 14.5, COLOR[c], 750, "middle")
        for j, s in enumerate(items):
            v.text(x + 18, 164 + j * 33, "✓" if c != "slate" else "○", 15, COLOR[c], 750)
            v.text(x + 42, 164 + j * 33, s, 14.5)
    v.rect(32, 448, 936, 56, TINT["red"], COLOR["red"])
    v.text(500, 472, "QUANTITATIVE EDGE NOT ESTABLISHED", 16, COLOR["red"], 750, "middle")
    v.text(500, 493, "The formulas are tested. Whether the trades make money has not been tested.", 14, INK, 400, "middle")
    v.save()


def roadmap():
    v = Svg("13-roadmap", 1000, 400, "Roadmap", "Six steps from the current version to a validated system.")
    v.head("What comes next", "Six steps, in this order. No dates are promised.")
    steps = [("Now", "V1.0", "Formulas, plan, report, tests", "green"), ("1", "Save runs", "Store every plan and its result", "blue"), ("2", "Collector", "Official read-only data APIs", "blue"), ("3", "Backtest", "At least 100 past sessions with costs", "purple"), ("4", "Calibrate", "Only then show a probability", "purple"), ("5", "Live alerts", "Attach a real feed to the monitor", "orange"), ("6", "Deploy", "Schedule, logs and failure alerts", "orange")]
    v.line("M60 150H940", LINE, 5)
    for i, (n, a, b, c) in enumerate(steps):
        x = 24 + i * 137
        v.parts.append(f'<circle cx="{x + 64}" cy="150" r="24" fill="{COLOR[c]}"/>')
        v.text(x + 64, 156, n, 15, WHITE, 750, "middle")
        v.rect(x, 194, 128, 128, TINT[c], COLOR[c])
        v.text(x + 64, 222, a, 15, COLOR[c], 750, "middle")
        v.lines(x + 64, 247, b, 16, 13.5, INK, 18, 400, "middle")
    v.text(500, 366, "If step 3 finds no edge after costs, the honest result is to stop there.", 15, COLOR["red"], 650, "middle")
    v.save()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    r = analyse(demo_snapshot())
    for f in (dashboard, architecture, session, data, engines, organization, gates, monitor, modules, file_map, readiness, roadmap):
        f()
    entry(r)
    pricing(r)
    print("Drew", len(list(OUT.glob("*.svg"))), "pictures")


if __name__ == "__main__":
    main()
