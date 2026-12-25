[← Home](../README.md) · **Guide 1 of 8** · [2. Data and connectors →](02-data-and-connectors.md)

# 1. Architecture

![Twelve layers](images/01-architecture.svg)

**Full table:** [System layers](source/01-system-layers.md)

OPEN OIS turns market data into **four conditional plans**: QQQ call, QQQ put, SPY call and SPY put. It then gives one answer: a named setup, `WAIT FOR CONFIRMATION` or `NO TRADE`.

## The trading day

![Trading day](images/02-session.svg)

## Who does what

| Part | Does | Never does |
|---|---|---|
| **AI agent** (such as Claude, with the [master prompt](../prompts/OPEN_OIS_MASTER_PROMPT_v4.1.txt)) | Calls the connectors, reads news, scores the evidence | Invents a price |
| **Python package** (`open_ois/`) | Checks data, runs formulas, builds plans, draws the report | Logs in, reads an account or sends an order |
| **You** | Set the limits and make every trade decision | |

## Four design rules

1. **Missing stays missing.** An empty feed lowers coverage. It is never filled in.
2. **Calculate once.** Every page reads one result, so numbers cannot disagree.
3. **A score cannot pass a gate.** Even a strong bias stops at one failed check.
4. **Same input, same output.** The simulation uses a fixed seed.

## Libraries

| Library | Used for | Needed? |
|---|---|---|
| Python 3.12 or newer | Everything | Yes |
| NumPy | Pricing tree and simulation | Yes |
| Playwright with Chromium | Printing the PDF | Only for PDF |
| Python standard library | Dates, statistics, tests | Built in |

The charts are plain SVG drawn by the package. There is no charting library.

---

[← Home](../README.md) · **Guide 1 of 8** · [2. Data and connectors →](02-data-and-connectors.md)
