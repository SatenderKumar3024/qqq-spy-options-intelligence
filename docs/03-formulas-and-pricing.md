[← Home](../README.md) · [← 2. Data and connectors](02-data-and-connectors.md) · **Guide 3 of 8** · [4. Analysts, managers and CEO →](04-analysts-managers-ceo.md)

# 3. Formulas and pricing

![Ten formula groups](images/04-engines.svg)

**Full table:** [All 131 formulas](source/04-formulas.md), each linked to its code.

![Four charts](images/11-pricing.svg)

## The ones that matter most

| Question | Formula |
|---|---|
| What is the option worth? | Black–Scholes, or a 400-step tree for early exercise |
| How far can price move in an hour? | `S × √(variance left today × share of that hour)` |
| Where is gamma concentrated? | `gamma × open interest × 100 × S² × 1%` per strike |
| How much confirmation is needed? | `max(2 ticks, ½ spread, 20% of opening ATR)` |
| What is the most to pay? | `low-IV value at target 1 ÷ 1.20` |

## Read these numbers with care

- **GEX is a model.** It assumes calls are positive and puts negative. Nobody publishes real dealer positions.
- **Expected move is not a forecast.** It is a typical size, without a direction.
- **"No-edge" odds are not a win rate.** They show what happens when price moves at random.

## Formula tested, data still missing

GARCH, SVI, IV rank, signed flow and calibration all have correct maths. They are not fitted or fed with real history. See [modules marked 🟠](source/03-modules.md).

---

[← Home](../README.md) · [← 2. Data and connectors](02-data-and-connectors.md) · **Guide 3 of 8** · [4. Analysts, managers and CEO →](04-analysts-managers-ceo.md)
