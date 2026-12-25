[← Home](../../README.md) · [Source index](README.md) · [Next →](03-modules.md)

# Connectors

![Connectors](../images/03-data.svg)

| Source | Role | Gives | What the 28 Dec 2026 run found |
|---|---|---|---|
| Moomoo | Primary | Full-volume bars, option chain, Greeks, open interest, max pain, rate odds | Extended-hours and full-market volume confirmed |
| TradingView | Second | Daily bars, 27 cross-asset quotes, calendar, news, watchlists | Intraday volume covers only part of the market; not used for VWAP |
| Interactive Brokers | Cross-check | Contract search, option bid and ask, price history | Used for quotes only; account tools are never called |
| Web news | Confirmation | Dated reports of material events | Each item needs a source and date |

---

*Built from `config/` by `tools/build_docs.py`. Edit the configuration, not this page.*
