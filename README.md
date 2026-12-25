[![QQQ and SPY Options Intelligence at a glance](docs/images/00-dashboard.svg)](docs/01-architecture.md)

# QQQ & SPY Options Intelligence (OPEN OIS)

**V1.0 · By Satender Kumar, system owner and CEO**

OPEN OIS is a research system for same-day QQQ and SPY options. It checks market data, runs tested formulas and writes four conditional trade plans in a seven-page report. If the evidence is not good enough, it says **wait** or **no trade**.

**Read it here** · [Sample report](docs/sample-report/README.md) · [Start with Guide 1](docs/01-architecture.md) · [Master prompt](prompts/README.md) · [All 131 formulas](docs/source/04-formulas.md) · [Roadmap](ROADMAP.md)

> **Current stage: V1.0, working offline.** The formulas, plans and report run today on invented data. Real data is collected by an AI agent, one run at a time. There is no live monitoring, no schedule and no proven trading edge. This is research, not financial advice, and it never places trades.

> **© 2026 Satender Kumar. All rights reserved.** This repository is for viewing. To download, copy or use any part of it, [ask first](#viewing-and-copyright).

## What the report looks like

Seven pages, more charts than text. This sample uses invented prices and real calculations.

| | | |
|---|---|---|
| [![Page 1](docs/sample-report/page-1.png)](docs/sample-report/README.md) | [![Page 2](docs/sample-report/page-2.png)](docs/sample-report/README.md) | [![Page 3](docs/sample-report/page-3.png)](docs/sample-report/README.md) |
| [![Page 4](docs/sample-report/page-4.png)](docs/sample-report/README.md) | [![Page 5](docs/sample-report/page-5.png)](docs/sample-report/README.md) | [![Page 6](docs/sample-report/page-6.png)](docs/sample-report/README.md) |

[![Page 7: the trade plan](docs/sample-report/page-7.png)](docs/sample-report/README.md)

[Read the full-size pages](docs/sample-report/README.md) · [Download the PDF](docs/sample-report/OPEN_OIS_SAMPLE_DEMO.pdf)

## The whole system in one picture

![Twelve layers](docs/images/01-architecture.svg)

## How one plan is calculated

[![Entry engine](docs/images/07-entry.svg)](docs/05-entry-gates-and-monitor.md)

## What is real here and what is not

[![Working code, AI agent steps and designed parts](docs/images/12-readiness.svg)](docs/08-what-is-real.md)

| Part | State |
|---|---|
| 131 formulas | ✅ In Python, each with a known-answer test |
| 120 research modules | ✅ 52 tested code · 🟠 17 partly built · 🔵 16 AI agent steps · ⚪ 35 designed only |
| Entry plans, gates, seven-page PDF | ✅ Working |
| Nine analysts, three managers, CEO score | 🟠 The maths is code; an AI agent scores the evidence. They are not nine separate agents |
| Moomoo, TradingView, IBKR | 🔵 Called by an AI agent through MCP; the adapters are in this repository |
| Live monitoring | 🟠 The rules are tested on saved bars; no live feed is attached |
| Automatic schedule, database, cloud deployment | ⚪ Designed only |
| Win rate or trading edge | ⚪ **Not established** |

## Try it in one minute

```bash
pip install -r requirements.txt
python -m open_ois
```

```text
Setup      Trigger      TP1      TP2     Stop Strike  Entry    Max    R1    R2  Grade
SPY CALL    373.77   374.51   375.00   373.23    373   1.22   1.34  0.98  1.89  B

Decision: WAIT FOR CONFIRMATION   Best setup: SPY CALL
QUANTITATIVE EDGE NOT ESTABLISHED
```

One of the four plans is shown. Prices are invented. [Full setup, PDF and testing guide](docs/07-install-configure-test-deploy.md).

There is also an [interactive dashboard file](docs/index.html). Open it in a browser to switch the entry checks and search every module and formula.

## Learn it in order

| | |
|---|---|
| **[1. Architecture](docs/01-architecture.md)**<br>What does each layer do?<br><br>[![Architecture](docs/images/01-architecture.svg)](docs/01-architecture.md) | **[2. Data and connectors](docs/02-data-and-connectors.md)**<br>Where do prices come from?<br><br>[![Data and connectors](docs/images/03-data.svg)](docs/02-data-and-connectors.md) |
| **[3. Formulas and pricing](docs/03-formulas-and-pricing.md)**<br>How are options priced?<br><br>[![Formulas and pricing](docs/images/11-pricing.svg)](docs/03-formulas-and-pricing.md) | **[4. Analysts, managers and CEO](docs/04-analysts-managers-ceo.md)**<br>Who decides what?<br><br>[![Analysts, managers and CEO](docs/images/05-organization.svg)](docs/04-analysts-managers-ceo.md) |
| **[5. Entry, gates and monitor](docs/05-entry-gates-and-monitor.md)**<br>When is an entry allowed?<br><br>[![Entry, gates and monitor](docs/images/06-gates.svg)](docs/05-entry-gates-and-monitor.md) | **[6. The seven-page report](docs/06-report.md)**<br>What does the PDF show?<br><br>[![The seven-page report](docs/sample-report/preview.png)](docs/06-report.md) |
| **[7. Install, configure, test, deploy](docs/07-install-configure-test-deploy.md)**<br>How do I run it?<br><br>[![Install, configure, test, deploy](docs/images/10-file-map.svg)](docs/07-install-configure-test-deploy.md) | **[8. What is real](docs/08-what-is-real.md)**<br>What is missing?<br><br>[![What is real](docs/images/12-readiness.svg)](docs/08-what-is-real.md) |

## Main file and sub-files

![File map](docs/images/10-file-map.svg)

The [source index](docs/source/README.md) holds the exact tables:

| # | Sub-file | What it lists |
|---:|---|---|
| 1 | [System layers](docs/source/01-system-layers.md) | 12 layers, their input, output and state |
| 2 | [Connectors](docs/source/02-connectors.md) | What each data source gives |
| 3 | [Research modules](docs/source/03-modules.md) | All 120, with state and code |
| 4 | [Formulas](docs/source/04-formulas.md) | All 131, with definition and code |
| 5 | [Analysts and managers](docs/source/05-analysts-and-managers.md) | 9 analysts, 3 managers and their weights |
| 6 | [Entry gates](docs/source/06-gates.md) | 11 checks and when they pass |
| 7 | [Monitor states](docs/source/07-monitor-states.md) | 10 states after publishing |
| 8 | [Settings](docs/source/08-settings.md) | Every value you can change |
| 9 | [Report pages](docs/source/09-report-pages.md) | What each page shows |

## Roadmap

[![Six next steps](docs/images/13-roadmap.svg)](ROADMAP.md)

## What is in each folder

| Path | Contents |
|---|---|
| `open_ois/` | The Python package |
| `open_ois/report/` | The seven-page PDF template |
| `prompts/` | Master prompt v4.1 and the two original specifications |
| `config/` | Settings, layers, modules and formulas |
| `docs/` | Eight guides, diagrams, reference tables and the dashboard |
| `examples/` | Invented macro, news and evidence for the demo |
| `tests/` | Maths, rules, links, pictures and secret checks |
| `tools/` | Rebuilds the pictures and reference tables |

## Viewing and copyright

**© 2026 Satender Kumar. All rights reserved.**

You are welcome to view everything here and to share a link. This is not open source. You need written permission before you download, copy, change, publish or use any part of it.

**To ask:** email [khushyanil@gmail.com](mailto:khushyanil@gmail.com?subject=OPEN%20OIS%20permission%20request) with your name, what you want to use, and why. No reply means no permission.

The full terms are in the [licence notice](LICENSE).

Moomoo, TradingView, Interactive Brokers, QQQ and SPY are names of their owners. This project is not connected to them.
