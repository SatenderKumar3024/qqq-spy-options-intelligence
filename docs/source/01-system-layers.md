[← Home](../../README.md) · [Source index](README.md) · [Next →](02-connectors.md)

# System layers

![System layers](../images/01-architecture.svg)

| Layer | Name | Job | Takes in | Passes on | State |
|---|---|---|---|---|---|
| L01 | Owner | Sets the instruments, the session and the limits | Your settings | Run order | 🔵 AI agent step |
| L02 | Connectors | Reads market data through MCP, read-only | Moomoo, TradingView, IBKR, news | Raw responses | 🔵 AI agent step |
| L03 | Adapters | Turns every feed into one shape | Raw responses | Clean bars and chains | ✅ Tested code |
| L04 | Validation | Finds old, partial or crossed data | Clean data | Quality score and flags | ✅ Tested code |
| L05 | Formula engines | Calculates every number once | Valid data | Indicators, Greeks, GEX, moves | ✅ Tested code |
| L06 | Nine analysts | Read separate parts of the evidence | Scored evidence | Nine scores | 🟠 Partly built |
| L07 | Three managers and CEO score | Combine the scores with fixed weights | Nine scores | One score, one bias | ✅ Tested code |
| L08 | Entry engine | Sets trigger, targets, stop and premium | Levels and chain | Four conditional plans | ✅ Tested code |
| L09 | Gates | Stops a plan that is not verified | Plans and live checks | One decision | ✅ Tested code |
| L10 | Report | Draws the seven pages | One result file | PDF and preview | ✅ Tested code |
| L11 | Live monitor | Follows a published plan bar by bar | Completed 1-minute bars | Alerts, never orders | 🟠 Partly built |
| L12 | Learning | Scores old forecasts and recalibrates | Saved outcomes | Tested probabilities | ⚪ Designed only |

---

*Built from `config/` by `tools/build_docs.py`. Edit the configuration, not this page.*
