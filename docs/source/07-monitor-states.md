[← Home](../../README.md) · [Source index](README.md) · [Next →](08-settings.md)

# Monitor states

![Monitor states](../images/08-monitor.svg)

| State | Meaning |
|---|---|
| `PUBLISHED` | The plan is written |
| `MONITORING` | Waiting for a close beyond the trigger |
| `WATCH` | Triggered, but something fails |
| `TRIGGERED` | Every entry check passes |
| `TRACKING` | Following targets and stop |
| `TARGET_1_REACHED` | The ETF reached target 1 |
| `TARGET_2_REACHED` | The ETF reached target 2 |
| `INVALIDATED` | The stop level was reached |
| `EXPIRED` | The entry window closed |
| `UNVERIFIED` | The data cannot prove what happened |

---

*Built from `config/` by `tools/build_docs.py`. Edit the configuration, not this page.*
