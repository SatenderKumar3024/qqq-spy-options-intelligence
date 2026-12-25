[← Home](../../README.md) · [Source index](README.md) · [Next →](05-analysts-and-managers.md)

# All 131 formulas

![All 131 formulas](../images/04-engines.svg)

Every formula links to its Python function. [tests/test_formulas.py](../../tests/test_formulas.py) checks each one against a known answer.

## Prices and quotes

| ID | Formula | Definition | Code |
|---|---|---|---|
| F01 | Simple return | `R = (Sₜ − Sₜ₋₁)/Sₜ₋₁` | [`market.simple_return`](../../open_ois/market.py) |
| F02 | Log return | `rₜ = ln(Sₜ/Sₜ₋₁)` | [`market.log_return`](../../open_ois/market.py) |
| F03 | Standardized signal | `Z = (x − HistoricalMean)/HistoricalSD` | [`market.z_score`](../../open_ois/market.py) |
| F04 | Correlation | `ρ = Cov(X,Y)/(σₓσᵧ)` | [`market.correlation`](../../open_ois/market.py) |
| F05 | Beta | `β = Cov(Rₓ,Rₘ)/Var(Rₘ)` | [`market.beta`](../../open_ois/market.py) |
| F06 | Economic surprise | `Zsurprise = (Actual − Consensus − HistoricalMeanSurprise)/HistoricalSurpriseSD` | [`market.economic_surprise`](../../open_ois/market.py) |
| F07 | Weighted index contribution | `IndexReturn ≈ Σ(wᵢrᵢ)` | [`market.index_contribution`](../../open_ois/market.py) |
| F08 | Futures basis | `Basis = FuturesPrice − ComparableSpotPrice` | [`market.futures_basis`](../../open_ois/market.py) |
| F09 | Gap | `Gap = PremarketPrice − PreviousClose; Gap% = 100 × Gap/PreviousClose` | [`market.gap`](../../open_ois/market.py) |
| F10 | Midpoint and spread | `Mid = (Bid + Ask)/2; Spread = Ask − Bid; RelativeSpread = Spread/Mid` | [`market.quote`](../../open_ois/market.py) |

## Option value and Greeks

| ID | Formula | Definition | Code |
|---|---|---|---|
| F11 | Intrinsic and extrinsic value | `CALLIntrinsic = max(S−K,0); PUTIntrinsic = max(K−S,0); Extrinsic = Premium − Intrinsic` | [`options.extrinsic`](../../open_ois/options.py) |
| F12 | Moneyness | `SpotLogMoneyness = ln(K/S); ForwardLogMoneyness = ln(K/F)` | [`options.log_moneyness`](../../open_ois/options.py) |
| F13 | Expiration clock | `T = max(ExpirationValuationTimestampUTC − ValuationTimestampUTC,0)/31,536,000` | [`options.years_to_expiry`](../../open_ois/options.py) |
| F14 | Black–Scholes parameters | `d1 = [ln(S/K)+(r−q+σ²/2)T]/(σ√T); d2 = d1−σ√T` | [`options.d1_d2`](../../open_ois/options.py) |
| F15 | European CALL | `C = S exp(−qT)Φ(d1) − K exp(−rT)Φ(d2)` | [`options.european_call`](../../open_ois/options.py) |
| F16 | European PUT | `P = K exp(−rT)Φ(−d2) − S exp(−qT)Φ(−d1)` | [`options.european_put`](../../open_ois/options.py) |
| F17 | American CRR pricing | `u = exp(σ√Δt); d = 1/u; p = [exp((r−q)Δt)−d]/(u−d); V = max(Intrinsic, exp(−rΔt)[pVᵤ+(1−p)Vd])` | [`options.american_crr`](../../open_ois/options.py) |
| F18 | Implied volatility | `Solve Price(σ) = ObservedPrice for σ` | [`options.implied_volatility`](../../open_ois/options.py) |
| F19 | Delta | `CALLDelta = exp(−qT)Φ(d1); PUTDelta = exp(−qT)[Φ(d1)−1]` | [`options.delta`](../../open_ois/options.py) |
| F20 | Gamma | `Γ = exp(−qT)φ(d1)/(Sσ√T)` | [`options.gamma`](../../open_ois/options.py) |
| F21 | Vega | `ν = S exp(−qT)φ(d1)√T` | [`options.vega`](../../open_ois/options.py) |
| F22 | CALL theta | `ΘCALL = −S exp(−qT)φ(d1)σ/(2√T) − rK exp(−rT)Φ(d2) + qS exp(−qT)Φ(d1)` | [`options.call_theta`](../../open_ois/options.py) |
| F23 | PUT theta | `ΘPUT = −S exp(−qT)φ(d1)σ/(2√T) + rK exp(−rT)Φ(−d2) − qS exp(−qT)Φ(−d1)` | [`options.put_theta`](../../open_ois/options.py) |
| F24 | Rho | `CALLRho = KT exp(−rT)Φ(d2); PUTRho = −KT exp(−rT)Φ(−d2)` | [`options.rho`](../../open_ois/options.py) |
| F25 | Premium repricing | `ChangeV ≈ ΔChangeS + 0.5Γ(ChangeS)² + νChangeσ + ΘChangeTime + Vanna(ChangeS)(Changeσ) + 0.5Vomma(Changeσ)²` | [`options.premium_change`](../../open_ois/options.py) |

## Advanced Greeks and positioning

| ID | Formula | Definition | Code |
|---|---|---|---|
| F26 | Advanced Greeks | `Vanna = ∂²V/(∂S∂σ); Charm = ∂Δ/∂t; Vomma = ∂²V/∂σ²; Speed = ∂Γ/∂S; Color = ∂Γ/∂t; Zomma = ∂Γ/∂σ; Veta = ∂Vega/∂t; Ultima = ∂Vomma/∂σ; DualDelta = ∂V/∂K; DualGamma = ∂²V/∂K²` | [`options.advanced_greeks`](../../open_ois/options.py) |
| F27 | Elasticity | `Elasticity = ΔS/V` | [`options.elasticity`](../../open_ois/options.py) |
| F28 | Full premium repricing | `Vh = PricingModel(Sh,K,T−h,σh,r,Dividends,ExerciseStyle)` | [`options.reprice`](../../open_ois/options.py) |
| F29 | European put-call parity | `C−P = S exp(−qT)−K exp(−rT)` | [`options.parity_gap`](../../open_ois/options.py) |
| F30 | Synthetic forward | `F = K+exp(rT)(C−P)` | [`options.synthetic_forward`](../../open_ois/options.py) |
| F31 | Expiration break-even | `CALL = K+EntryPremium; PUT = K−EntryPremium` | [`options.expiry_break_even`](../../open_ois/options.py) |
| F32 | Put/call ratios | `PCRVolume = TotalPutVolume/TotalCallVolume; PCROI = TotalPutOI/TotalCallOI` | [`exposure.put_call_ratio`](../../open_ois/exposure.py) |
| F33 | Volume and OI | `VolumeOI = ContractVolume/ApplicableOI; ChangeOI = CurrentPublishedOI−PreviousPublishedOI` | [`exposure.volume_to_oi`](../../open_ois/exposure.py) |
| F34 | Premium turnover | `Turnover = Σ(TradePrice×Quantity×Multiplier)` | [`exposure.premium_turnover`](../../open_ois/exposure.py) |
| F35 | Weighted strike | `VolumeWeightedStrike = Σ(KᵢVolumeᵢ)/ΣVolumeᵢ; OIWeightedStrike = Σ(KᵢOIᵢ)/ΣOIᵢ` | [`exposure.weighted_strike`](../../open_ois/exposure.py) |
| F36 | Strike concentration | `HHI = Σwᵢ²` | [`exposure.strike_concentration`](../../open_ois/exposure.py) |
| F37 | Gross GEX | `GrossGEX = Σ[abs(Γᵢ)×OIᵢ×Mᵢ×S²×0.01]` | [`exposure.gross_gex`](../../open_ois/exposure.py) |
| F38 | Signed GEX scenario | `SignedGEX = Σ[sᵢΓᵢOIᵢMᵢS²×0.01]` | [`exposure.signed_gex`](../../open_ois/exposure.py) |
| F39 | Dollar delta exposure | `DEX = Σ(sᵢΔᵢOIᵢMᵢS)` | [`exposure.dollar_delta`](../../open_ois/exposure.py) |
| F40 | Vega and theta exposure | `VEX = Σ(sᵢVegaᵢOIᵢMᵢ); TEX = Σ(sᵢThetaᵢOIᵢMᵢ)` | [`exposure.vega_theta_exposure`](../../open_ois/exposure.py) |
| F41 | Vanna and charm exposure | `VannaExposure = Σ(sᵢVannaᵢOIᵢMᵢ); CharmExposure = Σ(sᵢCharmᵢOIᵢMᵢ)` | [`exposure.vanna_charm_exposure`](../../open_ois/exposure.py) |
| F42 | Gamma flip | `Solve SignedGEX(S*) = 0` | [`exposure.gamma_flip`](../../open_ois/exposure.py) |
| F43 | Max pain | `MaxPain = strike x that minimises Σ[CallOIᵢMᵢmax(x−Kᵢ,0) + PutOIᵢMᵢmax(Kᵢ−x,0)]` | [`exposure.max_pain`](../../open_ois/exposure.py) |

## Volatility and expected move

| ID | Formula | Definition | Code |
|---|---|---|---|
| F44 | Historical volatility | `HV = StandardDeviation(DailyLogReturns)×√252` | [`volatility.historical_volatility`](../../open_ois/volatility.py) |
| F45 | Realized variance | `RealizedVariance = Σrᵢ²; RealizedVolatility = √RealizedVariance` | [`volatility.realized`](../../open_ois/volatility.py) |
| F46 | Parkinson variance | `Variance = Σ[ln(Hᵢ/Lᵢ)]²/(4N ln2)` | [`volatility.parkinson`](../../open_ois/volatility.py) |
| F47 | Garman–Klass variance | `Variance = Mean{0.5[ln(H/L)]²−(2ln2−1)[ln(C/O)]²}` | [`volatility.garman_klass`](../../open_ois/volatility.py) |
| F48 | EWMA | `σₜ² = λσₜ₋₁²+(1−λ)rₜ₋₁²` | [`volatility.ewma_variance`](../../open_ois/volatility.py) |
| F49 | GARCH | `σₜ² = ω+αεₜ₋₁²+βσₜ₋₁²` | [`volatility.garch_variance`](../../open_ois/volatility.py) |
| F50 | IV rank | `IVRank = 100×(CurrentIV−MinimumIV)/(MaximumIV−MinimumIV)` | [`volatility.iv_rank`](../../open_ois/volatility.py) |
| F51 | IV percentile | `IVPercentile = 100×Count(HistoricalIV below CurrentIV)/N` | [`volatility.iv_percentile`](../../open_ois/volatility.py) |
| F52 | Variance risk premium | `VRP = ImpliedVariance−ExpectedPhysicalRealizedVariance` | [`volatility.variance_risk_premium`](../../open_ois/volatility.py) |
| F53 | Forward variance | `ForwardVariance = (σ₂²T₂−σ₁²T₁)/(T₂−T₁)` | [`volatility.forward_variance`](../../open_ois/volatility.py) |
| F54 | Volatility skew | `RR25 = IV25CALL−IV25PUT; BF25 = (IV25CALL+IV25PUT)/2−IVATM` | [`volatility.skew`](../../open_ois/volatility.py) |
| F55 | Total variance | `w(k,T) = σimp²(k,T)×T` | [`volatility.total_variance`](../../open_ois/volatility.py) |
| F56 | SVI | `w(k) = a+b[ρ(k−m)+√((k−m)²+η²)]` | [`volatility.svi`](../../open_ois/volatility.py) |
| F57 | Standard expected move | `ExpectedMove ≈ Sσ√T` | [`volatility.expected_move`](../../open_ois/volatility.py) |
| F58 | Opening-session variance profile | `OpeningVarianceShare(h) = RealizedVarianceDuringOpeningHorizon(h)/TotalRegularSessionRealizedVariance` | [`volatility.opening_share`](../../open_ois/volatility.py) |
| F59 | Seasonality-adjusted opening expected move | `ExpectedMoveOpening(h) = S×√[ForecastDailyRegularSessionVariance×OpeningVarianceShare(h)]` | [`volatility.opening_expected_move`](../../open_ois/volatility.py) |
| F60 | Opening variance fallback | `If opening data is missing: OpeningVariance = one session × clock share, labelled an estimate` | [`volatility.opening_fallback`](../../open_ois/volatility.py) |
| F61 | ATM straddle proxy | `ATMStraddle = ATMCALLPremium+ATMPUTPremium` | [`volatility.atm_straddle`](../../open_ois/volatility.py) |
| F62 | Risk-neutral density | `fQ(K) = exp(rT)×∂²C/∂K²` | [`volatility.risk_neutral_density`](../../open_ois/volatility.py) |

## Probability and scenarios

| ID | Formula | Definition | Code |
|---|---|---|---|
| F63 | Physical directional probability | `P(Sₜ>K) = Φ([ln(S₀/K)+(μ−σ²/2)T]/[σ√T])` | [`probability.probability_above`](../../open_ois/probability.py) |
| F64 | Risk-neutral expiration probability | `CALLITM = Φ(d2); PUTITM = Φ(−d2)` | [`probability.risk_neutral_itm`](../../open_ois/probability.py) |
| F65 | Bayesian inference | `P(H∣E) = P(E∣H)P(H)/P(E)` | [`probability.bayes`](../../open_ois/probability.py) |
| F66 | Conditional historical frequency | `P(Event∣Regime) = Count(EventAndRegime)/Count(Regime)` | [`probability.conditional_frequency`](../../open_ois/probability.py) |
| F67 | Monte Carlo underlying paths | `Sₜ₊Δt = Sₜ exp[(μ−σ²/2)Δt+σ√ΔtZ]` | [`probability.simulate`](../../open_ois/probability.py) |
| F68 | Target-touch probability | `PTouch = PathsTouchingTargetBeforeDeadline/ValidPaths` | [`probability.touch`](../../open_ois/probability.py) |
| F69 | Target-before-invalidation probability | `PTargetFirst = PathsReachingTargetBeforeInvalidationAndDeadline/ValidPaths` | [`probability.target_first`](../../open_ois/probability.py) |
| F70 | Time-limited premium appreciation probability | `POP = PathsWithPositiveNetPremiumChange/ValidPaths` | [`probability.premium_gain`](../../open_ois/probability.py) |
| F71 | Expected value | `EV = Mean(NetHypotheticalOutcomes)` | [`probability.expected_value`](../../open_ois/probability.py) |
| F72 | Monte Carlo sampling uncertainty | `SE = √[p(1−p)/N]` | [`probability.sampling_error`](../../open_ois/probability.py) |
| F73 | Probability calibration | `Brier = Mean((PredictedProbability−Outcome)²); LogLoss = −Mean[y ln(p)+(1−y)ln(1−p)]; ECE = Σ[(BinCount/N)×abs(BinMeanProbability−BinObservedFrequency)]` | [`probability.calibration`](../../open_ois/probability.py) |

## Structure and microstructure

| ID | Formula | Definition | Code |
|---|---|---|---|
| F74 | VWAP | `VWAP = Σ(Price×Volume)/ΣVolume` | [`market.vwap`](../../open_ois/market.py) |
| F75 | Anchored VWAP | `AVWAP = Σ(Price×Volume)/ΣVolume from the specified anchor.` | [`market.anchored_vwap`](../../open_ois/market.py) |
| F76 | Time-adjusted relative volume | `RVOL = CurrentCumulativeVolume/HistoricalMeanCumulativeVolumeAtSameTime` | [`market.relative_volume`](../../open_ois/market.py) |
| F77 | True range | `TR = max(High−Low,abs(High−PreviousClose),abs(Low−PreviousClose))` | [`market.true_range`](../../open_ois/market.py) |
| F78 | ATR | `ATR = WilderSmoothedAverage(TR)` | [`market.atr`](../../open_ois/market.py) |
| F79 | EMA | `EMAₜ = αPriceₜ+(1−α)EMAₜ₋₁; α = 2/(N+1)` | [`market.ema`](../../open_ois/market.py) |
| F80 | RSI | `RSI = 100−100/(1+AverageGain/AverageLoss)` | [`market.rsi`](../../open_ois/market.py) |
| F81 | ADX | `ADX = Wilder average of 100 × ∣DI⁺ − DI⁻∣/(DI⁺ + DI⁻)` | [`market.adx`](../../open_ois/market.py) |
| F82 | Momentum | `MomentumZ = (CurrentReturn−HistoricalMeanReturn)/HistoricalReturnSD` | [`market.momentum_z`](../../open_ois/market.py) |
| F83 | Relative strength | `RelativeStrength = InstrumentReturn−BenchmarkReturn` | [`market.relative_strength`](../../open_ois/market.py) |
| F84 | Order-book imbalance | `OBI = (BidSize−AskSize)/(BidSize+AskSize)` | [`market.order_book_imbalance`](../../open_ois/market.py) |
| F85 | Microprice | `Microprice = (Ask×BidSize+Bid×AskSize)/(BidSize+AskSize)` | [`market.microprice`](../../open_ois/market.py) |
| F86 | Signed premium flow | `SignedPremiumFlow = Σ(AggressorSign×TradePrice×Quantity×Multiplier)` | [`market.signed_premium_flow`](../../open_ois/market.py) |
| F87 | Signed delta flow | `SignedDeltaFlow = Σ(AggressorSign×Delta×Quantity×Multiplier)` | [`market.signed_delta_flow`](../../open_ois/market.py) |
| F88 | Cumulative signed volume | `CVD = Σ(AggressorSign×Quantity)` | [`market.cumulative_signed_volume`](../../open_ois/market.py) |
| F89 | Effective spread | `EffectiveSpread = 2×AggressorSign×(TradePrice−ContemporaneousMidpoint)` | [`market.effective_spread`](../../open_ois/market.py) |

## Entry, targets and invalidation

| ID | Formula | Definition | Code |
|---|---|---|---|
| F90 | Reference-level ranking | `LevelScore = 0.40ProximityScore + 0.35HistoricalReactionScore + 0.25IndependentConfluenceScore` | [`levels.level_score`](../../open_ois/levels.py) |
| F91 | Historical opening ATR | `Average true range of opening one-minute bars over past sessions` | [`levels.opening_atr`](../../open_ois/levels.py) |
| F92 | Opening confirmation buffer | `B = max(2×TickSize, 0.5×UnderlyingSpread, 0.20×HistoricalOpeningATR1m)` | [`levels.entry_buffer`](../../open_ois/levels.py) |
| F93 | Buffer fallback | `Used when opening-bar history is missing; labelled UNCALIBRATED` | [`levels.buffer_fallback`](../../open_ois/levels.py) |
| F94 | CALL breakout trigger | `CALLTrigger = SelectedResistance+B` | [`levels.call_trigger`](../../open_ois/levels.py) |
| F95 | PUT breakdown trigger | `PUTTrigger = SelectedSupport−B` | [`levels.put_trigger`](../../open_ois/levels.py) |
| F96 | CALL reclaim | `CALLReclaim = ReclaimedSupportOrVWAP+B` | [`levels.call_reclaim`](../../open_ois/levels.py) |
| F97 | PUT rejection | `PUTRejection = RejectedResistanceOrVWAP−B` | [`levels.put_rejection`](../../open_ois/levels.py) |
| F98 | Pullback zone | `PullbackZone = [ReferenceLevel−B, ReferenceLevel+B]` | [`levels.pullback_zone`](../../open_ois/levels.py) |
| F99 | Directional displacement | `Displacement = Direction×(CurrentUnderlyingPrice−ActivationLevel); Direction = +1 for CALL.; Direction = −1 for PUT.` | [`levels.displacement`](../../open_ois/levels.py) |
| F100 | Maximum chase distance | `MaximumChase = 0.25×ExpectedMoveForSelectedHoldingHorizon` | [`levels.maximum_chase`](../../open_ois/levels.py) |
| F101 | Target 1 | `Target1 = min(EntryUnderlying+0.5×ExpectedMove, NextValidatedResistance); Target1 = max(EntryUnderlying−0.5×ExpectedMove, NextValidatedSupport)` | [`levels.target_1`](../../open_ois/levels.py) |
| F102 | Target 2 | `Target2 = min(EntryUnderlying+ExpectedMove, NextRelevantUpperBarrier); Target2 = max(EntryUnderlying−ExpectedMove, NextRelevantLowerBarrier)` | [`levels.target_2`](../../open_ois/levels.py) |
| F103 | Structural invalidation | `CALLInvalidation = RelevantSupportingStructure−InvalidationBuffer; PUTInvalidation = RelevantResistingStructure+InvalidationBuffer` | [`levels.invalidation`](../../open_ois/levels.py) |
| F104 | Invalidation buffer | `InvalidationBuffer = max(EntryBuffer, 0.35×HistoricalOpeningATR1m)` | [`levels.invalidation_buffer`](../../open_ois/levels.py) |

## Premiums and trade economics

| ID | Formula | Definition | Code |
|---|---|---|---|
| F105 | Target premium | `TargetPremiumj = AmericanPricingModel(TargetUnderlyingj,K,RemainingTimej,ForecastIVj,r,Dividends)` | [`options.reprice`](../../open_ois/options.py) |
| F106 | Estimated executable exit bid | `EstimatedExitBid = max(TheoreticalPremium−EstimatedExitSpread/2,0)` | [`options.exit_bid`](../../open_ois/options.py) |
| F107 | Premium appreciation | `PremiumReturn% = 100×(ExitBid−EntryAsk−AdditionalPerShareCosts)/EntryAsk` | [`options.premium_return`](../../open_ois/options.py) |
| F108 | Maximum acceptable premium | `MaximumEntryPremium = (ConservativeTargetExitBid−AdditionalPerShareCosts)/(1+RequiredFractionalReturn)` | [`options.maximum_entry`](../../open_ois/options.py) |
| F109 | Reference opening ask | `ReferenceOpeningAsk = ModeledOpeningMidpoint+EstimatedOpeningSpread/2` | [`options.reference_ask`](../../open_ois/options.py) |
| F110 | Minimum indicative premium | `MinimumIndicativePremium = max(ValidTickSize,ReferenceOpeningAsk−PremiumUncertaintyAllowance)` | [`options.minimum_indicative`](../../open_ois/options.py) |
| F111 | Acceptable entry range | `EntryRange = [MinimumIndicativePremium,MaximumEntryPremium]` | [`options.entry_range`](../../open_ois/options.py) |
| F112 | Modeled favorable premium movement | `W = TargetExitBid−EntryAsk−AdditionalCosts` | [`options.favorable_move`](../../open_ois/options.py) |
| F113 | Modeled adverse premium movement | `L = EntryAsk−EstimatedInvalidationExitBid+AdditionalCosts` | [`options.adverse_move`](../../open_ois/options.py) |
| F114 | Target-to-invalidation efficiency | `EfficiencyRatio = W/L` | [`options.efficiency`](../../open_ois/options.py) |
| F115 | Binary break-even probability | `PBE = (GrossLoss+FixedCost)/(GrossWin+GrossLoss)` | [`options.break_even_probability`](../../open_ois/options.py) |
| F116 | Net expected premium efficiency | `NetEfficiency = [ExpectedExitBid−EntryAsk−AdditionalCosts]/EntryAsk` | [`options.net_efficiency`](../../open_ois/options.py) |

## Provider cross-checks

| ID | Formula | Definition | Code |
|---|---|---|---|
| F117 | Absolute discrepancy | `Dabs = abs(PriceA−PriceB)` | [`market.absolute_discrepancy`](../../open_ois/market.py) |
| F118 | Relative discrepancy | `Drel = Dabs/abs(ReferencePrice)` | [`market.relative_discrepancy`](../../open_ois/market.py) |
| F119 | Basis-point discrepancy | `Dbps = 10,000×Drel` | [`market.bps_discrepancy`](../../open_ois/market.py) |
| F120 | Spread-normalized discrepancy | `Dspread = Dabs/max(ComparableSpread,TickSize)` | [`market.spread_discrepancy`](../../open_ois/market.py) |
| F121 | Median absolute deviation | `MAD = median(abs(xᵢ−median(x)))` | [`market.mad`](../../open_ois/market.py) |
| F122 | Robust Z-score | `RobustZ = 0.67449×(x−median(x))/MAD` | [`market.robust_z`](../../open_ois/market.py) |
| F123 | Adaptive tolerance | `Tolerance = max(2×TickSize,1.5×ComparableSpread,3×HistoricalDiscrepancySD)` | [`market.adaptive_tolerance`](../../open_ois/market.py) |

## Decision and scoring

| ID | Formula | Definition | Code |
|---|---|---|---|
| F124 | Signal score | `SignalScore = 100×tanh(Z/2)` | [`decision.signal_score`](../../open_ois/decision.py) |
| F125 | Analyst score | `AnalystScore = Σ(AvailableWeight×SignalScore)/ΣAvailableWeights` | [`decision.analyst_score`](../../open_ois/decision.py) |
| F126 | Executive score | `ExecutiveScore = 0.20D1+0.45D2+0.35D3` | [`decision.executive_score`](../../open_ois/decision.py) |
| F127 | Forecast mean absolute error | `ForecastMAE = Mean(abs(Forecast−Observation))` | [`probability.mae`](../../open_ois/probability.py) |
| F128 | Forecast root mean square error | `ForecastRMSE = √Mean((Forecast−Observation)²)` | [`probability.rmse`](../../open_ois/probability.py) |
| F129 | Forecast bias | `ForecastBias = Mean(Forecast−Observation)` | [`probability.bias`](../../open_ois/probability.py) |
| F130 | Maximum favourable excursion | `MaximumFavorableExcursion = max(favourable move from entry), 0 or more` | [`probability.favorable_excursion`](../../open_ois/probability.py) |
| F131 | Maximum adverse excursion | `MaximumAdverseExcursion = max(adverse move from entry), 0 or more` | [`probability.adverse_excursion`](../../open_ois/probability.py) |

---

*Built from `config/` by `tools/build_docs.py`. Edit the configuration, not this page.*
