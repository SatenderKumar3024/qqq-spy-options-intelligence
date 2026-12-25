[← Home](../README.md) · [← 7. Install, configure, test, deploy](07-install-configure-test-deploy.md) · **Guide 8 of 8**

# 8. What is real

![Readiness](images/12-readiness.svg)

## The 120 modules

![Modules](images/09-modules.svg)

**Full table:** [All 120 modules](source/03-modules.md)

## What has been checked

| Check | Result |
|---|---|
| 131 formulas against known answers | Pass; run the tests yourself |
| Same input gives the same output | Pass |
| All pre-market plans for 28 December 2026 rebuilt from the saved data | Reported match on every trigger, target, stop and premium. The market data is private, so you cannot repeat this check here |
| Seven pages looked at one by one | Done for the sample report |
| **Do the plans make money?** | **Not tested** |

## Known weak points

1. No backtest. Every limit and weight is a starting guess.
2. Option exits are estimates. Real spreads can be wider, mostly near news.
3. Open interest updates once a day, so GEX is always one day behind.
4. The AI's evidence scores depend on judgement.
5. The room rule was added after one missed level. It needs testing on many days.

The next steps are in the [roadmap](../ROADMAP.md).

---

[← Home](../README.md) · [← 7. Install, configure, test, deploy](07-install-configure-test-deploy.md) · **Guide 8 of 8**
