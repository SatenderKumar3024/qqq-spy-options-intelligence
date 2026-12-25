[← Home](../README.md) · [← 4. Analysts, managers and CEO](04-analysts-managers-ceo.md) · **Guide 5 of 8** · [6. The seven-page report →](06-report.md)

# 5. Entry, gates and monitor

![One plan](images/07-entry.svg)

## The gates

![Eleven checks](images/06-gates.svg)

**Full table:** [Gates](source/06-gates.md)

Before the open, the live checks are `PENDING`, so the strongest possible answer is `WAIT FOR CONFIRMATION`.

## ETF price and option premium are different things

| | Watch the ETF price | Watch the option premium |
|---|---|---|
| Enter | One-minute close beyond the trigger | Ask at or below the maximum |
| Exit | Target or stop level reached | Estimated value only; the real bid may differ |

If the trigger is reached but the premium is too high, the state is `WATCH`. Do not chase it.

## After publishing

![Monitor](images/08-monitor.svg)

**Full table:** [Monitor states](source/07-monitor-states.md)

If one bar touches both a target and the stop, the monitor says `UNVERIFIED`. It does not guess which came first.

Try it: `python -m open_ois monitor`

---

[← Home](../README.md) · [← 4. Analysts, managers and CEO](04-analysts-managers-ceo.md) · **Guide 5 of 8** · [6. The seven-page report →](06-report.md)
