[← Home](../README.md) · [← 3. Formulas and pricing](03-formulas-and-pricing.md) · **Guide 4 of 8** · [5. Entry, gates and monitor →](05-entry-gates-and-monitor.md)

# 4. Analysts, managers and CEO

![Organization](images/05-organization.svg)

**Full table:** [Analysts and managers](source/05-analysts-and-managers.md)

## How a score is made

1. The AI agent gives each piece of evidence a strength **Z**, plus for up and minus for down.
2. Code turns it into −100 to +100: `100 × tanh(Z / 2)`.
3. Nine analyst scores become three manager scores, then one CEO score.

| CEO score | Meaning |
|---|---|
| 60 or more, either way | Strong bias |
| 30 to 59 | Conditional bias |
| Below 30 | Wait |

## The weights change with the day

| Type of day | DM01 Macro | DM02 Options | DM03 Intraday |
|---|---:|---:|---:|
| Normal | 20% | 45% | 35% |
| Big event | 35% | 35% | 30% |
| Gamma | 15% | 55% | 30% |
| Trend | 15% | 35% | 50% |
| Range | 15% | 50% | 35% |

## Honest limits

- These are **nine roles in one review**, not nine independent AI agents.
- Step 1 is a judgement. Two runs may score the same news differently.
- The weights come from the specification. They have not been tested on past sessions.
- Page 7 groups the nine analysts into five short roles to save space.

---

[← Home](../README.md) · [← 3. Formulas and pricing](03-formulas-and-pricing.md) · **Guide 4 of 8** · [5. Entry, gates and monitor →](05-entry-gates-and-monitor.md)
