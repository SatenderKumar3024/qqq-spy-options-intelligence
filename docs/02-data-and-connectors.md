[← Home](../README.md) · [← 1. Architecture](01-architecture.md) · **Guide 2 of 8** · [3. Formulas and pricing →](03-formulas-and-pricing.md)

# 2. Data and connectors

![Data flow](images/03-data.svg)

**Full table:** [Connectors](source/02-connectors.md)

## How the MCP connection works

MCP lets an AI app call an outside service. **This repository is not an MCP server and contains no keys.**

1. Connect Moomoo, TradingView and Interactive Brokers inside your AI app. You sign in there.
2. Give the AI the [master prompt](../prompts/OPEN_OIS_MASTER_PROMPT_v4.1.txt).
3. It calls market-data tools only and saves the answers.
4. [`adapters.py`](../open_ois/adapters.py) turns them into one shape.

⚠️ A connector may also offer account or order tools. Turn those off in your AI app if you can. The prompt forbids them, but a prompt is not a lock.

## What the first real run taught us

| Problem | Fix |
|---|---|
| TradingView intraday volume held only part of the market | `intraday_volume_ok` compares it with the daily total. VWAP uses Moomoo |
| Moomoo stamps the **end** of each bar | The adapter moves it to the start |
| A swing high from three weeks earlier was missed | Daily swing levels are now always included |

## The snapshot

`analyse(snapshot)` needs this for each ETF:

| Field | Contents |
|---|---|
| `daily` | At least 200 daily bars |
| `m1` | About 20 sessions of one-minute bars |
| `session_m5` | Last session in five-minute bars, full-market volume |
| `after_hours`, `premarket` | Last, high and low. Pre-market may be missing |
| `chain` | Keys like `C500` and `P500`: bid, ask, volume, open interest, IV and Greeks |

[`demo_data.py`](../open_ois/demo_data.py) builds a complete example. The macro, news and evidence part is in [`context.demo.json`](../examples/context.demo.json).

---

[← Home](../README.md) · [← 1. Architecture](01-architecture.md) · **Guide 2 of 8** · [3. Formulas and pricing →](03-formulas-and-pricing.md)
