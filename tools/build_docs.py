"""Write docs/source/*.md and docs/index.html from config/*.json.

Run from the repository root:  python tools/build_docs.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from open_ois import load_config  # noqa: E402
from open_ois.demo_data import demo_snapshot  # noqa: E402
from open_ois.pipeline import analyse  # noqa: E402

S, SET = load_config("system"), load_config("settings")
MODULES, FORMULAS = load_config("modules")["modules"], load_config("formula_registry")["formulas"]
OUT = ROOT / "docs" / "source"
LABEL = dict(code="✅ Tested code", partial="🟠 Partly built", agent="🔵 AI agent step", designed="⚪ Designed only")
c = lambda x: str(x).replace("|", "\\|")


def table(head, rows): return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(c(x) for x in r) + " |" for r in rows])


def code_link(name):
    if not name:
        return "—"
    mod = name.rsplit(".", 1)[0].replace(".", "/")
    return f"[`{name}`](../../open_ois/{mod}.py)"


def grouped(items, head, row):
    out, groups = [], {}
    for x in items:
        groups.setdefault(x["group"], []).append(x)
    for g, xs in groups.items():
        out.append(f"## {g}\n\n" + table(head, [row(x) for x in xs]))
    return "\n\n".join(out)


PAGES = [
    ("01-system-layers", "System layers", "01-architecture", lambda: table(["Layer", "Name", "Job", "Takes in", "Passes on", "State"], [(l["id"], l["name"], l["job"], l["input"], l["output"], LABEL[l["status"]]) for l in S["layers"]])),
    ("02-connectors", "Connectors", "03-data", lambda: table(["Source", "Role", "Gives", "What the 28 Dec 2026 run found"], [(x["name"], x["role"], x["gives"], x["finding"]) for x in S["connectors"]])),
    ("03-modules", "All 120 research modules", "09-modules", lambda: grouped(MODULES, ["ID", "Module", "State", "Code", "Note"], lambda m: (m["id"], m["name"], LABEL[m["status"]], code_link(m["code"]), m["note"] or "—"))),
    ("04-formulas", "All 131 formulas", "04-engines", lambda: "Every formula links to its Python function. [tests/test_formulas.py](../../tests/test_formulas.py) checks each one against a known answer.\n\n" + grouped(FORMULAS, ["ID", "Formula", "Definition", "Code"], lambda f: (f["id"], f["name"], f"`{f['formula']}`".replace("|", "∣"), code_link(f["code"])))),
    ("05-analysts-and-managers", "Analysts, managers and CEO score", "05-organization", lambda: table(["Analyst", "Field", "Question", "Manager", "Weight"], [(a["id"], a["name"], a["question"], a["manager"], f"{a['weight']:.0%}") for a in S["analysts"]]) + "\n\n" + table(["Manager", "Desk", "Formula"], [(m["id"], m["name"], m["formula"]) for m in S["managers"]]) + f"\n\n**CEO score on a normal day:** `{S['ceo']}`"),
    ("06-gates", "Entry gates", "06-gates", lambda: table(["#", "Gate", "Passes when", "Required"], [(i + 1, g["name"], g["pass"], "Advice" if g["id"] in ("tp1", "risk_budget") else "Yes") for i, g in enumerate(S["gates"])])),
    ("07-monitor-states", "Monitor states", "08-monitor", lambda: table(["State", "Meaning"], [(f"`{s['id']}`", s["meaning"]) for s in S["states"]])),
    ("08-settings", "Settings", "02-session", lambda: "Edit [config/settings.json](../../config/settings.json). Every value is provisional until it is tested.\n\n" + table(["Setting", "Value"], [(f"`{k}`", "PENDING" if v is None else json.dumps(v)) for k, v in SET.items() if k[0] != "_"])),
    ("09-report-pages", "Report pages", "10-file-map", lambda: table(["Page", "Title", "Shows"], [(i + 1, p["title"], p["shows"]) for i, p in enumerate(S["pages"])]) + "\n\n[See all seven pages](../sample-report/README.md)"),
]


def sources():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, (name, title, picture, body) in enumerate(PAGES):
        nxt = f" · [Next →]({PAGES[i + 1][0]}.md)" if i + 1 < len(PAGES) else ""
        pic = "" if name == "09-report-pages" else f"![{title}](../images/{picture}.svg)\n\n"
        (OUT / f"{name}.md").write_text(f"[← Home](../../README.md) · [Source index](README.md){nxt}\n\n# {title}\n\n{pic}{body()}\n\n---\n\n*Built from `config/` by `tools/build_docs.py`. Edit the configuration, not this page.*\n", encoding="utf-8")
    rows = [(i + 1, f"[{t}]({n}.md)") for i, (n, t, _, _) in enumerate(PAGES)]
    (OUT / "README.md").write_text("[← Home](../../README.md)\n\n# Source files\n\nThe exact reference tables. They are built from the same configuration files that the code reads.\n\n" + table(["#", "File"], rows) + "\n\n**Original specifications:** [SK-QOI v6.2](../../prompts/history/SK-QOI_v6.2.txt) · [OPEN OIS v3.0](../../prompts/history/OPEN_OIS_v3.0.txt)\n", encoding="utf-8")


def dashboard():
    r = analyse(demo_snapshot())
    plans = [dict(name=f"{u} {n}", strike=s["strike"], trigger=s["trigger"], t1=s["t1"], t2=s["t2"], stop=s["stop"], entry=s["entry"], maximum=s["maximum"], ps=s["premium_stop"], p1=s["premium_t1"], p2=s["premium_t2"], r1=round(s["r1"], 2), r2=round(s["r2"], 2), grade=s["grade"], structure=s["gates"]["structure"]) for (u, n), s in r["setups"].items()]
    data = dict(plans=plans, best=" ".join(r["best"]), gates=S["gates"], modules=[[m["id"], m["name"], m["group"], m["status"], m["note"]] for m in MODULES], formulas=[[f["id"], f["name"], f["group"], f["formula"], f["code"]] for f in FORMULAS])
    html = (ROOT / "tools" / "dashboard_template.html").read_text(encoding="utf-8")
    (ROOT / "docs" / "index.html").write_text(html.replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")), encoding="utf-8")


if __name__ == "__main__":
    sources()
    dashboard()
    print("Wrote", len(PAGES), "reference pages and the dashboard")
