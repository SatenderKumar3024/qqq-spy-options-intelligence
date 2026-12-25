[← Home](../../README.md) · [Source index](README.md) · [Next →](04-formulas.md)

# All 120 research modules

![All 120 research modules](../images/09-modules.svg)

## Setup and access

| ID | Module | State | Code | Note |
|---|---|---|---|---|
| M00 | Exchange calendar | 🔵 AI agent step | — | Trading calendar |
| M01 | MCP discovery | 🔵 AI agent step | — | Connector discovery |
| M02 | Watchlist extraction | 🔵 AI agent step | — | Watchlist names read |
| M03 | Instrument normalization | ✅ Tested code | [`adapters.moomoo_bars`](../../open_ois/adapters.py) | — |
| M04 | Entitlements | ⚪ Designed only | — | — |
| M05 | Session and timestamps | ✅ Tested code | [`structure.resample`](../../open_ois/structure.py) | — |

## Prices and futures

| ID | Module | State | Code | Note |
|---|---|---|---|---|
| M06 | Underlying prices | ✅ Tested code | [`adapters.tradingview_bars`](../../open_ois/adapters.py) | — |
| M07 | Quotes, depth and spread | ✅ Tested code | [`market.quote`](../../open_ois/market.py) | — |
| M08 | Overnight and premarket activity | 🔵 AI agent step | — | Extended-hours bars |
| M09 | Multi-timeframe OHLCV | ✅ Tested code | [`structure.read_structure`](../../open_ois/structure.py) | — |
| M10 | Historical reference levels | ✅ Tested code | [`levels.level_score`](../../open_ois/levels.py) | — |
| M11 | Opening gaps | ✅ Tested code | [`market.gap`](../../open_ois/market.py) | — |
| M12 | Index futures | 🔵 AI agent step | — | ES and NQ quotes |
| M13 | Futures basis and rollover | 🟠 Partly built | [`market.futures_basis`](../../open_ois/market.py) | Formula only |

## Macro and cross-asset

| ID | Module | State | Code | Note |
|---|---|---|---|---|
| M14 | Index constituent contributions | 🟠 Partly built | [`market.index_contribution`](../../open_ois/market.py) | Formula only |
| M15 | Sector rotation | 🔵 AI agent step | — | Sector ETF quotes |
| M16 | Market breadth | ⚪ Designed only | — | — |
| M17 | Volatility indices | 🔵 AI agent step | — | VIX and VXN; VIX1D missing |
| M18 | Volatility futures | ⚪ Designed only | — | — |
| M19 | Treasury and real yields | 🔵 AI agent step | — | Nominal yields only; real yields missing |
| M20 | Treasury futures and bonds | ⚪ Designed only | — | — |
| M21 | Credit conditions | ⚪ Designed only | — | — |
| M22 | Dollar and currencies | 🔵 AI agent step | — | DXY and major pairs |
| M23 | Precious metals | 🔵 AI agent step | — | Gold and silver quotes |
| M24 | Energy | 🔵 AI agent step | — | Oil quotes |
| M25 | International markets | 🔵 AI agent step | — | Index quotes |
| M26 | Cryptocurrency | ⚪ Designed only | — | — |
| M27 | Economic indicators | 🔵 AI agent step | — | Releases, actual against forecast |
| M28 | Monetary policy and liquidity | 🔵 AI agent step | — | Policy rate and hike odds |
| M29 | Economic calendar | 🔵 AI agent step | — | US calendar |
| M30 | News and catalysts | 🔵 AI agent step | — | News search with dated sources |

## Options chain and positioning

| ID | Module | State | Code | Note |
|---|---|---|---|---|
| M31 | Option contract identity | ✅ Tested code | [`adapters.occ_symbol`](../../open_ois/adapters.py) | — |
| M32 | Options chains | ✅ Tested code | [`adapters.moomoo_chain`](../../open_ois/adapters.py) | — |
| M33 | Option premiums | ✅ Tested code | [`options.exit_bid`](../../open_ois/options.py) | — |
| M34 | Option OHLCV and VWAP | ⚪ Designed only | — | — |
| M35 | Intrinsic and extrinsic value | ✅ Tested code | [`options.intrinsic`](../../open_ois/options.py) | — |
| M36 | Primary Greeks | ✅ Tested code | [`options.delta`](../../open_ois/options.py) | — |
| M37 | Advanced Greeks | ✅ Tested code | [`options.advanced_greeks`](../../open_ois/options.py) | — |
| M38 | Implied volatility | ✅ Tested code | [`options.implied_volatility`](../../open_ois/options.py) | — |
| M39 | Volume and open interest | ✅ Tested code | [`exposure.volume_to_oi`](../../open_ois/exposure.py) | — |
| M40 | Put/call ratios | ✅ Tested code | [`exposure.put_call_ratio`](../../open_ois/exposure.py) | — |
| M41 | Moneyness distribution | ✅ Tested code | [`options.log_moneyness`](../../open_ois/options.py) | — |
| M42 | Strike concentration | ✅ Tested code | [`exposure.strike_concentration`](../../open_ois/exposure.py) | — |
| M43 | Gross gamma exposure | ✅ Tested code | [`exposure.gross_gex`](../../open_ois/exposure.py) | — |
| M44 | Signed positioning scenarios | ✅ Tested code | [`exposure.signed_gex`](../../open_ois/exposure.py) | Dealer signs are assumed |
| M45 | Advanced exposures | 🟠 Partly built | [`exposure.vanna_charm_exposure`](../../open_ois/exposure.py) | Formula only; dealer signs are assumed |
| M46 | Gamma flip and walls | ✅ Tested code | [`exposure.gamma_flip`](../../open_ois/exposure.py) | — |
| M47 | Max pain | ✅ Tested code | [`exposure.max_pain`](../../open_ois/exposure.py) | — |

## Volatility and flow

| ID | Module | State | Code | Note |
|---|---|---|---|---|
| M48 | Historical and realized volatility | ✅ Tested code | [`volatility.realized`](../../open_ois/volatility.py) | — |
| M49 | Forecast volatility | 🟠 Partly built | [`volatility.garch_variance`](../../open_ois/volatility.py) | Formula only; parameters are not fitted |
| M50 | IV rank and percentile | 🟠 Partly built | [`volatility.iv_rank`](../../open_ois/volatility.py) | Formula only; needs IV history |
| M51 | Variance risk premium | 🟠 Partly built | [`volatility.variance_risk_premium`](../../open_ois/volatility.py) | Formula only |
| M52 | Volatility skew | ✅ Tested code | [`volatility.skew`](../../open_ois/volatility.py) | — |
| M53 | Volatility surface | 🟠 Partly built | [`volatility.svi`](../../open_ois/volatility.py) | SVI formula only; no surface is fitted |
| M54 | Time-and-sales | ⚪ Designed only | — | — |
| M55 | Trade classification | ⚪ Designed only | — | — |
| M56 | Premium flow | 🟠 Partly built | [`market.signed_premium_flow`](../../open_ois/market.py) | Formula only; needs classified trades |
| M57 | Delta flow | 🟠 Partly built | [`market.signed_delta_flow`](../../open_ois/market.py) | Formula only; needs classified trades |
| M58 | Blocks and sweeps | ⚪ Designed only | — | — |

## Structure, pricing and entry

| ID | Module | State | Code | Note |
|---|---|---|---|---|
| M59 | Liquidity | ✅ Tested code | [`validation.check_quote`](../../open_ois/validation.py) | — |
| M60 | VWAP and volume profile | ✅ Tested code | [`structure.volume_profile`](../../open_ois/structure.py) | — |
| M61 | Market structure | ✅ Tested code | [`structure.swings`](../../open_ois/structure.py) | — |
| M62 | Support and resistance | ✅ Tested code | [`levels.room_rule`](../../open_ois/levels.py) | — |
| M63 | Opening scenarios | ⚪ Designed only | — | — |
| M64 | European and American pricing | ✅ Tested code | [`options.american_crr`](../../open_ois/options.py) | — |
| M65 | Dynamic premium repricing | ✅ Tested code | [`options.reprice`](../../open_ois/options.py) | — |
| M66 | Expected movement | ✅ Tested code | [`volatility.opening_expected_move`](../../open_ois/volatility.py) | — |
| M67 | Bayesian probability | 🟠 Partly built | [`probability.bayes`](../../open_ois/probability.py) | Formula only |
| M68 | Monte Carlo simulation | ✅ Tested code | [`probability.simulate`](../../open_ois/probability.py) | — |
| M69 | First-passage probability | ✅ Tested code | [`probability.touch`](../../open_ois/probability.py) | — |
| M70 | Target-before-invalidation probability | ✅ Tested code | [`probability.target_first`](../../open_ois/probability.py) | — |
| M71 | Premium appreciation probability | 🟠 Partly built | [`probability.premium_gain`](../../open_ois/probability.py) | Formula only |
| M72 | Expected value | 🟠 Partly built | [`probability.expected_value`](../../open_ois/probability.py) | Formula only |
| M73 | Contract ranking | ✅ Tested code | [`pipeline.analyse_instrument`](../../open_ois/pipeline.py) | — |
| M74 | Entry premium optimization | ✅ Tested code | [`options.maximum_entry`](../../open_ois/options.py) | — |
| M75 | Targets and opportunity expiration | ✅ Tested code | [`levels.target_1`](../../open_ois/levels.py) | — |

## Validation and report

| ID | Module | State | Code | Note |
|---|---|---|---|---|
| M76 | Provider validation | ✅ Tested code | [`market.adaptive_tolerance`](../../open_ois/market.py) | — |
| M77 | Model uncertainty | ⚪ Designed only | — | — |
| M78 | Executive synthesis | ✅ Tested code | [`decision.decide`](../../open_ois/decision.py) | — |
| M79 | PDF generation | ✅ Tested code | [`report.render.to_pdf`](../../open_ois/report/render.py) | — |

## Advanced option models

| ID | Module | State | Code | Note |
|---|---|---|---|---|
| M80 | Put-call parity | ✅ Tested code | [`options.parity_gap`](../../open_ois/options.py) | — |
| M81 | Static arbitrage | ⚪ Designed only | — | — |
| M82 | Synthetic forward | ✅ Tested code | [`options.synthetic_forward`](../../open_ois/options.py) | — |
| M83 | Risk-neutral density | 🟠 Partly built | [`volatility.risk_neutral_density`](../../open_ois/volatility.py) | Formula only |
| M84 | Distribution moments and tails | ⚪ Designed only | — | — |
| M85 | Straddle and strangle proxies | ✅ Tested code | [`volatility.atm_straddle`](../../open_ois/volatility.py) | — |
| M86 | IV crush | ⚪ Designed only | — | — |
| M87 | Theta decay curve | ✅ Tested code | [`options.theta`](../../open_ois/options.py) | — |
| M88 | Dynamic gamma and delta | ✅ Tested code | [`options.gamma`](../../open_ois/options.py) | — |
| M89 | Strike sensitivity | ✅ Tested code | [`pipeline.analyse_instrument`](../../open_ois/pipeline.py) | — |
| M90 | Dividends and early exercise | ⚪ Designed only | — | — |
| M91 | Multipliers and adjusted contracts | ⚪ Designed only | — | — |
| M92 | Expired option history | ⚪ Designed only | — | — |

## Session behaviour and operations

| ID | Module | State | Code | Note |
|---|---|---|---|---|
| M93 | Opening auction | ⚪ Designed only | — | — |
| M94 | Gap continuation and reversal | ⚪ Designed only | — | — |
| M95 | Intraday seasonality | ✅ Tested code | [`volatility.opening_share`](../../open_ois/volatility.py) | — |
| M96 | Complex orders | ⚪ Designed only | — | — |
| M97 | Live trigger state machine | 🟠 Partly built | [`decision.Monitor`](../../open_ois/decision.py) | Tested on saved bars; no live feed is attached |
| M98 | Deadline and PDF quality | ✅ Tested code | [`report.render.to_pdf`](../../open_ois/report/render.py) | — |
| M99 | Deterministic replay | ✅ Tested code | [`pipeline.analyse`](../../open_ois/pipeline.py) | Same input gives the same output |

## Data quality and audit

| ID | Module | State | Code | Note |
|---|---|---|---|---|
| M100 | Source latency | ⚪ Designed only | — | — |
| M101 | Quote staleness | 🟠 Partly built | [`decision.check_gates`](../../open_ois/decision.py) | Checks the age you supply; no live feed is attached |
| M102 | Consolidated and venue quotes | ⚪ Designed only | — | — |
| M103 | Trade corrections | ⚪ Designed only | — | — |
| M104 | Quote conditions | ⚪ Designed only | — | — |
| M105 | Bid/ask/midpoint IV | ✅ Tested code | [`options.implied_volatility`](../../open_ois/options.py) | Works for any price; the pipeline uses the midpoint |
| M106 | Spread distribution | ⚪ Designed only | — | — |
| M107 | Expiration liquidity | ⚪ Designed only | — | — |
| M108 | Relative contract volume | ⚪ Designed only | — | — |
| M109 | Surface interpolation | ⚪ Designed only | — | — |
| M110 | Spot–volatility dependence | ⚪ Designed only | — | — |
| M111 | Event jumps | ⚪ Designed only | — | — |
| M112 | Premium forecast intervals | ✅ Tested code | [`options.entry_range`](../../open_ois/options.py) | — |
| M113 | Simulation convergence | ✅ Tested code | [`probability.sampling_error`](../../open_ois/probability.py) | — |
| M114 | Probability calibration | 🟠 Partly built | [`probability.calibration`](../../open_ois/probability.py) | Metrics only; nothing is calibrated yet |
| M115 | Model drift | ⚪ Designed only | — | — |
| M116 | Duplicate alert suppression | 🟠 Partly built | [`decision.Monitor`](../../open_ois/decision.py) | Tested on saved bars |
| M117 | Connection recovery | ⚪ Designed only | — | — |
| M118 | Snapshot lineage | ⚪ Designed only | — | — |
| M119 | Delivery and operational audit | ⚪ Designed only | — | — |

---

*Built from `config/` by `tools/build_docs.py`. Edit the configuration, not this page.*
