"""One known-answer check for every formula, F01 to F131.

Expected values are worked by hand, taken from identities, or found by differentiating the price numerically.
"""
import math
import unittest
from datetime import datetime, timezone

from open_ois import decision as d, exposure as e, levels as l, load_config, market as m, options as o, probability as p, volatility as v

A = (100, 100, 1, .05, 0, .20)  # textbook case: S, K, T, r, q, volatility
B = (100, 102, .5, .04, .01, .25)
CALL = lambda S=100, K=102, T=.5, r=.04, q=.01, s=.25: o.european_call(S, K, T, r, q, s)
PUT = lambda S=100, K=102, T=.5, r=.04, q=.01, s=.25: o.european_put(S, K, T, r, q, s)


def slope(f, x, h): return (f(x + h) - f(x - h)) / (2 * h)
def curve(f, x, h): return (f(x + h) - 2 * f(x) + f(x - h)) / h ** 2


ROWS = [dict(strike=100, cp=1, oi=200, volume=40, gamma=.05, delta=.6, vega=.1, theta=-.2, vanna=.3, charm=.4),
        dict(strike=95, cp=-1, oi=100, volume=60, gamma=.04, delta=-.3, vega=.2, theta=-.1, vanna=.1, charm=.2)]
TRADES = [(1, 2.0, 3, .5), (-1, 1.0, 4, .25)]
PATHS = p.np.array([[101, 103, 99], [99, 97, 104], [100, 101, 100], [102, 98, 97]], float)
T0, T1 = datetime(2030, 1, 7, 14, 30, tzinfo=timezone.utc), datetime(2030, 1, 7, 21, tzinfo=timezone.utc)
g = o.advanced_greeks(*B, 1)
gm = lambda **k: slope(lambda S: o.delta(S, 102, k.get("T", .5), .04, .01, k.get("s", .25), 1), 100, .01)
up = [float(i) for i in range(1, 60)]

# formula: (result, expected value, places)
CASES = {
    "F01": (m.simple_return(110, 100), .10, 9), "F02": (m.log_return(math.e, 1), 1, 9), "F03": (m.z_score(4, [1, 2, 3]), 2, 9),
    "F04": (m.correlation([1, 2, 3], [6, 4, 2]), -1, 9), "F05": (m.beta([2, 4, 6], [1, 2, 3]), 2, 9), "F06": (m.economic_surprise(3.5, 3, .1, .2), 2, 9),
    "F07": (m.index_contribution([.6, .4], [.01, -.02]), -.002, 9), "F08": (m.futures_basis(105, 100), 5, 9), "F09": (m.gap(102, 100), (2, 2), 9),
    "F10": (m.quote(1.9, 2.1), (2, .2, .1), 9), "F11": (o.extrinsic(7, 105, 100, 1), 2, 9), "F12": (o.log_moneyness(110, 100), math.log(1.1), 9),
    "F13": (o.years_to_expiry(T0, T1), 6.5 / 8760, 9), "F14": (o.d1_d2(*A), (.35, .15), 9), "F15": (o.european_call(*A), 10.4506, 4),
    "F16": (o.european_put(*A), 5.5735, 4), "F17": (o.american_crr(100, 100, 1, .05, 0, .20, -1), 6.0896, 2),
    "F18": (o.implied_volatility(10.450584, 100, 100, 1, .05, 0, 1), .20, 5), "F19": (o.delta(*B, 1), slope(lambda S: CALL(S=S), 100, .01), 6),
    "F20": (o.gamma(*B), curve(lambda S: CALL(S=S), 100, .05), 6), "F21": (o.vega(*B), slope(lambda s: CALL(s=s), .25, 1e-4), 4),
    "F22": (o.call_theta(*B), -slope(lambda T: CALL(T=T), .5, 1e-4), 4), "F23": (o.put_theta(*B), -slope(lambda T: PUT(T=T), .5, 1e-4), 4),
    "F24": (o.rho(*B, 1), slope(lambda r: CALL(r=r), .04, 1e-4), 4),
    "F25": (o.premium_change(.5, .1, 10, -20, 2, 4, 2, .01, .01), 1 + .2 + .1 - .2 + .04 + .0002, 9),
    "F26": (g["vanna"], slope(lambda S: o.vega(S, *B[1:]), 100, .01), 3), "F27": (o.elasticity(.5, 100, 2), 25, 9),
    "F28": (o.reprice(100, 100, 1, 1, .2, 0, 0, 1), 0, 9), "F29": (o.parity_gap(CALL(), PUT(), 100, 102, .5, .04, .01), 0, 9),
    "F30": (o.synthetic_forward(CALL(), PUT(), 102, .5, .04), 100 * math.exp(.03 * .5), 8), "F31": (o.expiry_break_even(100, 2, -1), 98, 9),
    "F32": (e.put_call_ratio(ROWS), 1.5, 9), "F33": (e.volume_to_oi(50, 200), .25, 9), "F34": (e.premium_turnover([(2, 3), (1, 4)]), 1000, 9),
    "F35": (e.weighted_strike(ROWS), 98.3333333, 6), "F36": (e.strike_concentration(ROWS), 5 / 9, 9), "F37": (e.gross_gex(ROWS, 100), 140000, 6),
    "F38": (e.signed_gex(ROWS, 100), 60000, 6), "F39": (e.dollar_delta(ROWS, 100), 1500000, 6), "F40": (e.vega_theta_exposure(ROWS), (0, -3000), 6),
    "F41": (e.vanna_charm_exposure(ROWS), (5000, 6000), 6), "F42": (e.gamma_flip(lambda x: x - 101, 95, 105), 101, 6), "F43": (e.max_pain(ROWS), 95, 9),
    "F44": (v.historical_volatility([.01, -.01, .01, -.01]), math.sqrt(.0004 / 3 * 252), 9), "F45": (v.realized([.03, .04]), (.0025, .05), 9),
    "F46": (v.parkinson([math.e], [1]), 1 / (4 * math.log(2)), 9), "F47": (v.garman_klass([1], [math.e], [1], [1]), .5, 9), "F48": (v.ewma_variance(.0004, .01), .000382, 9),
    "F49": (v.garch_variance(1e-6, .1, .8, .01, 1e-4), 9.1e-5, 12), "F50": (v.iv_rank(20, [10, 30]), 50, 9), "F51": (v.iv_percentile(25, [10, 20, 30, 40]), 50, 9),
    "F52": (v.variance_risk_premium(.04, .03), .01, 9), "F53": (v.forward_variance(.2, 1, .3, 2), .14, 9), "F54": (v.skew(.18, .24, .20), (-.06, .01), 9),
    "F55": (v.total_variance(.2, .5), .02, 9), "F56": (v.svi(.3, .01, .1, 0, 0, .4), .06, 9), "F57": (v.expected_move(100, .2, .25), 10, 9),
    "F58": (v.opening_share([2, 1, 1], 1), 2 / 3, 9), "F59": (v.opening_expected_move(100, .0004, .25), 1, 9), "F60": (v.opening_fallback([-.01, .02, .03]), (.02, .24), 9),
    "F61": (v.atm_straddle(1.2, 1.3), 2.5, 9), "F62": (v.risk_neutral_density(*(CALL(K=k) for k in (101, 102, 103)), 1, .04, .5), .0221, 3),
    "F63": (p.probability_above(100, 100, .02, .20, 1), .5, 9), "F64": (p.risk_neutral_itm(*A, 1), .559618, 5), "F65": (p.bayes(.8, .5, .5), .8, 9),
    "F66": (p.conditional_frequency([(1, 1), (1, 0), (0, 1)]), (.5, 2), 9), "F67": (p.simulate(100, [.01] * 20, 40000).mean() / 100, 1, 2),
    "F68": (p.touch(PATHS, 103, 1), .5, 9), "F69": (p.target_first(PATHS, 103, 97, 1), .25, 9), "F70": (p.premium_gain([1, -1, 0, 2]), .5, 9),
    "F71": (p.expected_value([1, -1, 3]), 1, 9), "F72": (p.sampling_error(.5, 100), .05, 9), "F73": (p.calibration([.8, .2], [1, 0]), dict(brier=.04, log_loss=-math.log(.8), ece=.2), 9),
    "F74": (m.vwap([10, 20], [1, 3]), 17.5, 9), "F75": (m.anchored_vwap([1, 10, 20], [9, 1, 3], 1), 17.5, 9), "F76": (m.relative_volume(150, [90, 110]), 1.5, 9),
    "F77": (m.true_range(10, 9, 12), 3, 9), "F78": (m.atr([1, 2, 3, 6], 3), 10 / 3, 9), "F79": (m.ema([1, 2], 3), 1.5, 9), "F80": (m.rsi([1, 2, 1, 2, 1], 4), 50, 9),
    "F81": (m.adx([x + 1 for x in up], up, [x + .5 for x in up]), 100, 9), "F82": (m.momentum_z(4, [1, 2, 3]), 2, 9), "F83": (m.relative_strength(.02, .005), .015, 9),
    "F84": (m.order_book_imbalance(300, 100), .5, 9), "F85": (m.microprice(10, 11, 3, 1), 10.75, 9), "F86": (m.signed_premium_flow(TRADES), 200, 9),
    "F87": (m.signed_delta_flow(TRADES), 50, 9), "F88": (m.cumulative_signed_volume(TRADES), -1, 9), "F89": (m.effective_spread(-1, 9.9, 10), .2, 9),
    "F90": (l.level_score(100, 50, 0), (57.5, 1), 9), "F91": (l.opening_atr([.1, .2, .9]), .2, 9), "F92": (l.entry_buffer(.5, .04), .10, 9), "F93": (l.buffer_fallback([.1, .2, .3]), .04, 9),
    "F94": (l.call_trigger(100, .051), 100.06, 9), "F95": (l.put_trigger(100, .051), 99.94, 9), "F96": (l.call_reclaim(100, .1, [101, 99, 101]), 100.1, 9),
    "F97": (l.put_rejection(100, .1, [99, 101, 99]), 99.9, 9), "F98": (l.pullback_zone(100, .1), (99.9, 100.1), 9), "F99": (l.displacement(-1, 98, 100), 2, 9), "F100": (l.maximum_chase(2), .5, 9),
    "F101": (l.target_1(100, 2, 1, 100.5), 100.5, 9), "F102": (l.target_2(100, 2, -1, 97), 98, 9), "F103": (l.invalidation(99, .2, 1), 98.8, 9), "F104": (l.invalidation_buffer(.05, .2), .07, 9),
    "F105": (o.reprice(100, 100, 1, 0, .2, .05, 0, 1), 10.4506, 1), "F106": (o.exit_bid(.01, .04), 0, 9), "F107": (o.premium_return(1.3, 1, .1), 20, 9), "F108": (o.maximum_entry(1.2), 1, 9),
    "F109": (o.reference_ask(1, .1), 1.05, 9), "F110": (o.minimum_indicative(.05, .1), .01, 9), "F111": (o.entry_range(1, 1.2), (1, 1.2), 9), "F112": (o.favorable_move(1.5, 1, .1), .4, 9),
    "F113": (o.adverse_move(1, .6, .1), .5, 9), "F114": (o.efficiency(.6, .4), 1.5, 9), "F115": (o.break_even_probability(60, 40), .4, 9), "F116": (o.net_efficiency(1.3, 1, .1), .2, 9),
    "F117": (m.absolute_discrepancy(1, 3), 2, 9), "F118": (m.relative_discrepancy(99, 100, 100), .01, 9), "F119": (m.bps_discrepancy(99, 100, 100), 100, 9), "F120": (m.spread_discrepancy(1, 1.1, 0), 10, 9),
    "F121": (m.mad([1, 2, 3, 4, 100]), 1, 9), "F122": (m.robust_z(5, [1, 2, 3, 4, 100]), 1.34898, 9), "F123": (m.adaptive_tolerance(.04, .01), .06, 9),
    "F124": (d.signal_score(2), 100 * math.tanh(1), 9), "F125": (d.analyst_score([(1, 50), (1, None), (2, -10)]), (10, .75), 9), "F126": (d.executive_score(100, 0, 0), 20, 9),
    "F127": (p.mae([1, 2], [2, 4]), 1.5, 9), "F128": (p.rmse([1, 2], [2, 4]), math.sqrt(2.5), 9), "F129": (p.bias([1, 2], [2, 4]), -1.5, 9),
    "F130": (p.favorable_excursion(100, [101, 103], [99, 98], 1), 3, 9), "F131": (p.adverse_excursion(100, [101, 103], [99, 98], 1), 2, 9),
}


class Formulas(unittest.TestCase):
    def near(self, got, want, places):
        if isinstance(want, dict):
            got, want = [got[k] for k in want], list(want.values())
        if not isinstance(want, (tuple, list)):
            got, want = [got], [want]
        self.assertEqual(len(got), len(want))
        for a, b in zip(got, want):
            self.assertAlmostEqual(a, b, places)

    def test_every_formula(self):
        ids = [f["id"] for f in load_config("formula_registry")["formulas"]]
        self.assertEqual(ids, list(CASES))
        for k, (got, want, places) in CASES.items():
            with self.subTest(formula=k):
                self.near(got, want, places)

    def test_all_ten_advanced_greeks(self):
        V = lambda s=.25, T=.5: o.vega(100, 102, T, .04, .01, s)
        vomma = lambda s: slope(lambda x: V(s=x), s, 1e-3)
        want = dict(charm=-slope(lambda T: o.delta(100, 102, T, .04, .01, .25, 1), .5, 1e-4), vomma=vomma(.25), zomma=slope(lambda s: gm(s=s), .25, 1e-3),
                    color=-slope(lambda T: gm(T=T), .5, 1e-3), veta=-slope(lambda T: V(T=T), .5, 1e-4), ultima=slope(vomma, .25, 1e-3),
                    speed=slope(lambda S: o.gamma(S, *B[1:]), 100, .01), dual_delta=slope(lambda K: CALL(K=K), 102, .01), dual_gamma=curve(lambda K: CALL(K=K), 102, .05))
        for k, w in want.items():
            with self.subTest(greek=k):
                self.assertAlmostEqual(g[k], w, delta=max(1e-4, abs(w) * .002))

    def test_edge_cases_are_refused_not_guessed(self):
        with self.assertRaises(ValueError):
            m.quote(2, 1)
        self.assertIsNone(o.implied_volatility(200, *A[:5], 1))
        self.assertIsNone(e.volume_to_oi(5, 0))
        self.assertIsNone(m.robust_z(5, [1, 1, 1]))
        self.assertIsNone(o.entry_range(2, 1))
        self.assertIsNone(l.buffer_fallback([]))
        self.assertIsNone(e.gamma_flip(lambda x: 1, 95, 105))
        self.assertEqual(o.european_call(105, 100, 0, .05, 0, .2), 5)


if __name__ == "__main__":
    unittest.main()
