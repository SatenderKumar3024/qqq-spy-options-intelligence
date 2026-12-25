[← Home](../../README.md) · [Source index](README.md) · [Next →](06-gates.md)

# Analysts, managers and CEO score

![Analysts, managers and CEO score](../images/05-organization.svg)

| Analyst | Field | Question | Manager | Weight |
|---|---|---|---|---|
| A01 | Economics and monetary policy | Do rates and releases help or hurt? | DM01 | 35% |
| A02 | News and geopolitics | Which confirmed event matters now? | DM01 | 30% |
| A03 | Cross-asset | Do futures, yields and leaders agree? | DM01 | 35% |
| A04 | Options chain and pricing | Which contract is fairly priced and liquid? | DM02 | 35% |
| A05 | Derivatives exposure | Where are the walls and the gamma flip? | DM02 | 30% |
| A06 | Volatility and probability | How far can price move before 11:30? | DM02 | 35% |
| A07 | Market structure | Is the trend up, down or sideways? | DM03 | 40% |
| A08 | Liquidity and flow | Is there real volume behind the move? | DM03 | 25% |
| A09 | Strategy and premium | Does the reward justify the premium? | DM03 | 35% |

| Manager | Desk | Formula |
|---|---|---|
| DM01 | Micro, macro and global | 0.35 A01 + 0.30 A02 + 0.35 A03 |
| DM02 | Options and quantitative | 0.35 A04 + 0.30 A05 + 0.35 A06 |
| DM03 | Intraday trading | 0.40 A07 + 0.25 A08 + 0.35 A09 |

**CEO score on a normal day:** `0.20 DM01 + 0.45 DM02 + 0.35 DM03`

---

*Built from `config/` by `tools/build_docs.py`. Edit the configuration, not this page.*
