"""python -m open_ois            run the made-up demo and print the plan
python -m open_ois report     also write the seven-page demo (HTML, and PDF when Playwright is installed)
python -m open_ois monitor    walk one demo setup through the state machine
"""
import argparse
from pathlib import Path

from .decision import Monitor
from .demo_data import demo_snapshot
from .pipeline import analyse


def show(r):
    print(r["meta"]["mode"], "- every price below is invented\n")
    for u, o in r["organisation"].items():
        print(f"{u}: score {o['score']:+.1f}, {o['bias']}, votes {o['votes']}, evidence coverage {o['coverage']:.0%}")
    print(f"\n{'Setup':<9} {'Trigger':>8} {'TP1':>8} {'TP2':>8} {'Stop':>8} {'Strike':>6} {'Entry':>6} {'Max':>6} {'R1':>5} {'R2':>5}  Grade")
    for (u, n), s in r["setups"].items():
        print(f"{u + ' ' + n:<9} {s['trigger']:>8.2f} {s['t1']:>8.2f} {s['t2']:>8.2f} {s['stop']:>8.2f} {s['strike']:>6} {s['entry']:>6.2f} {s['maximum']:>6.2f} {s['r1']:>5.2f} {s['r2']:>5.2f}  {s['grade']}")
    print(f"\nDecision: {r['decision']}" + (f"   Best setup: {' '.join(r['best'])}" if r["best"] else "") + "\nQUANTITATIVE EDGE NOT ESTABLISHED")


def main():
    a = argparse.ArgumentParser(prog="open_ois", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("command", nargs="?", default="demo", choices=["demo", "report", "monitor"])
    a.add_argument("--out", default="runs", help="folder for report files")
    a.add_argument("--browser", help="path to Chrome or Chromium")
    x = a.parse_args()
    snap = demo_snapshot()
    r = analyse(snap)
    r["snapshot"] = snap
    show(r)
    if x.command == "report":
        from .report.render import to_html, to_pdf
        out = Path(x.out)
        out.mkdir(parents=True, exist_ok=True)
        name = f"OPEN_OIS_QQQ_SPY_OPTIONS_{r['meta']['session']}_DEMO"
        html = to_html(r)
        (out / f"{name}.html").write_text(html, encoding="utf-8")
        print("\nWrote", out / f"{name}.html")
        try:
            room = to_pdf(html, out / f"{name}.pdf", x.browser)
            print("Wrote", out / f"{name}.pdf", "| free space per page:", room)
        except ImportError:
            print("PDF skipped: run `pip install playwright` and `playwright install chromium`")
    if x.command == "monitor" and r["best"]:
        s = r["setups"][r["best"]]
        m, d = Monitor(s["side"], s["trigger"], s["t1"], s["t2"], s["stop"], s["maximum"], s["chase"]), s["side"]
        print("\nReplay of", " ".join(r["best"]), "with invented bars")
        for p in (s["trigger"] - d * .5, s["trigger"] + d * .05, s["t1"], s["t2"]):
            m.update(p, p + .02, p - .02, s["entry"] - .02, s["entry"])
        for state, why in m.alerts:
            print(f"  {state:<17} {why}")


if __name__ == "__main__":
    main()
