[← Home](../../README.md) · [Source index](README.md) · [Next →](07-monitor-states.md)

# Entry gates

![Entry gates](../images/06-gates.svg)

| # | Gate | Passes when | Required |
|---|---|---|---|
| 1 | Session open | Inside 09:30 to 11:00 ET | Yes |
| 2 | Fresh ETF quote | 2 seconds old or less | Yes |
| 3 | Fresh option quote | 3 seconds old or less | Yes |
| 4 | Trigger closed | A full 1-minute candle beyond the trigger | Yes |
| 5 | VWAP and structure | Both agree with the side | Yes |
| 6 | Spread | 12% or less of the mid price | Yes |
| 7 | Event clear | No major release within 5 minutes | Yes |
| 8 | Premium | Ask at or below the maximum | Yes |
| 9 | Target 2 reward | 1.3R or more | Yes |
| 10 | Target 1 reward | 1.3R or more (advice only) | Advice |
| 11 | Risk budget | You decide this; never calculated | Advice |

---

*Built from `config/` by `tools/build_docs.py`. Edit the configuration, not this page.*
