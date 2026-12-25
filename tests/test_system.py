"""Rules, data checks, pipeline, monitor and report."""
import copy
import unittest
from datetime import datetime

from open_ois import adapters, decision, levels, load_config, validation
from open_ois.demo_data import demo_snapshot
from open_ois.pipeline import analyse
from open_ois.report.render import to_html

SNAP = demo_snapshot()
RESULT = analyse(SNAP)
RESULT["snapshot"] = SNAP


class Pipeline(unittest.TestCase):
    def test_same_input_gives_same_output(self):
        again = analyse(demo_snapshot())
        for k, s in RESULT["setups"].items():
            for f in ("trigger", "t1", "t2", "stop", "entry", "maximum", "no_edge_t1"):
                self.assertEqual(s[f], again["setups"][k][f])

    def test_every_plan_is_in_the_right_order(self):
        self.assertEqual(len(RESULT["setups"]), 4)
        for s in RESULT["setups"].values():
            d = s["side"]
            self.assertTrue(d * s["stop"] < d * s["trigger"] < d * s["t1"] < d * s["t2"])
            self.assertTrue(0 < s["premium_stop"] < s["entry"] < s["premium_t1"] < s["premium_t2"])
            self.assertAlmostEqual(s["r1"], (s["premium_t1"] - s["entry"]) / (s["entry"] - s["premium_stop"]))

    def test_no_plan_is_final_before_the_open(self):
        self.assertIn(RESULT["decision"], ("WAIT FOR CONFIRMATION", "NO TRADE"))

    def test_missing_evidence_is_not_neutral(self):
        snap = copy.deepcopy(SNAP)
        snap["context"]["evidence"]["SPY"]["A01"] = [[1, None]]
        o = analyse(snap)["organisation"]["SPY"]
        self.assertIsNone(o["analysts"]["A01"][0])
        self.assertEqual(o["votes"]["MISSING"], 1)
        self.assertLess(o["coverage"], RESULT["organisation"]["SPY"]["coverage"])


class Decisions(unittest.TestCase):
    LIVE = dict(in_window=True, etf_age_s=1, option_age_s=1, trigger_closed=True, structure_ok=True, spread=.05, event_clear=True, ask=1.0, maximum=1.1)

    def result(self, r2=1.5, **change):
        g = decision.check_gates({**self.LIVE, **change}, None, 1.4, r2)
        return decision.decide({("SPY", "CALL"): dict(grade="A", gates=g, percent=80, r2=r2)})[0]

    def test_all_gates_pass(self): self.assertEqual(self.result(), "SPY CALL")

    def test_each_required_gate_can_stop_a_plan(self):
        for change in (dict(in_window=False), dict(etf_age_s=9), dict(option_age_s=9), dict(trigger_closed=False), dict(structure_ok=False), dict(spread=.3), dict(event_clear=False), dict(ask=1.2), dict(r2=1.0)):
            with self.subTest(change=change):
                self.assertEqual(self.result(**change), "NO TRADE")

    def test_an_unknown_gate_means_wait(self): self.assertEqual(self.result(option_age_s=None), "WAIT FOR CONFIRMATION")

    def test_weights_add_to_one(self):
        for w in decision.DESK.values():
            self.assertAlmostEqual(sum(w.values()), 1)
        for w in decision.REGIME.values():
            self.assertAlmostEqual(sum(w), 1)

    def test_config_matches_code(self):
        s = load_config("system")
        self.assertEqual([g["id"] for g in s["gates"]], decision.GATES)
        for a in s["analysts"]:
            self.assertEqual(decision.DESK[a["manager"]][a["id"]], a["weight"])

    def test_room_rule_skips_a_crowded_level(self):
        self.assertEqual(levels.room_rule(100, [100, 100.2, 101.5], 1, 1.0, .05)[:2], (100.2, True))


class MonitorStates(unittest.TestCase):
    def monitor(self): return decision.Monitor(1, 100, 101, 102, 99, 1.1, .5)

    def test_full_path(self):
        m = self.monitor()
        for c in (99.5, 100.1, 101, 102):
            m.update(c, c, c - .1, .98, 1.0)
        self.assertEqual([a for a, _ in m.alerts], ["MONITORING", "TRIGGERED", "TRACKING", "TARGET_1_REACHED", "TARGET_2_REACHED"])

    def test_blocked_entries(self):
        for args, state in (((100.1, 100.1, 100, .98, 1.2), "WATCH"), ((100.9, 100.9, 100, .98, 1), "WATCH"), ((100.1, 100.1, 100), "UNVERIFIED"), ((100.1, 100.1, 100, .5, 1), "WATCH")):
            self.assertEqual(self.monitor().update(*args), state)

    def test_target_and_stop_in_one_bar_is_unverified(self):
        m = self.monitor()
        m.update(100.1, 100.1, 100, .98, 1)
        self.assertEqual(m.update(100, 101.2, 98.8), "UNVERIFIED")

    def test_stop_expiry_and_no_duplicates(self):
        m = self.monitor()
        m.update(99.5, 99.5, 99.4)
        m.update(99.6, 99.6, 99.5)
        self.assertEqual(len(m.alerts), 1)
        self.assertEqual(m.update(100.1, 100.1, 100, .98, 1, in_window=False), "EXPIRED")
        n = self.monitor()
        n.update(100.1, 100.1, 100, .98, 1)
        self.assertEqual(n.update(99, 99.5, 98.9), "INVALIDATED")


class Data(unittest.TestCase):
    def test_adapters(self):
        bar = adapters.moomoo_bars({"data": {"kline_list": [dict(time_key=1893513300000, open=1, high=2, low=1, close=2, volume=5, turnover=8)]}})[0]
        self.assertEqual(bar["t"].strftime("%H:%M"), "10:50")  # 15:55 UTC end stamp -> 10:50 New York start
        tv = adapters.tradingview_bars({"bars": dict(t=[1893513300], o=[1], h=[2], l=[1], c=[2], v=[5])})[0]
        self.assertEqual(tv["t"].strftime("%H:%M"), "10:55")
        ib = adapters.ibkr_bars(dict(time=["2030-01-07T14:30:00Z"], open=[1], high=[2], low=[1], close=[2], volume=[5]))[0]
        self.assertEqual(ib["t"].strftime("%H:%M"), "09:30")
        self.assertEqual(adapters.occ_symbol("SPY", datetime(2030, 1, 7), "C", 373.5), "SPY300107C00373500")

    def test_partial_volume_is_refused(self):
        self.assertFalse(adapters.intraday_volume_ok([dict(v=10)], 1000))
        self.assertTrue(adapters.intraday_volume_ok([dict(v=950)], 1000))

    def test_bad_data_is_labelled(self):
        self.assertEqual(validation.check_quote(dict(bid=2, ask=1))[0], "Q4")
        self.assertEqual(validation.check_quote(dict(bid=1, ask=2))[0], "Q3")
        self.assertEqual(validation.check_quote(dict(bid=1, ask=1.02))[0], "Q1")
        self.assertEqual(validation.check_greeks(dict(delta=-.5, gamma=.1), 1), "invalid")
        self.assertTrue(validation.check_bars([dict(t=1, o=1, h=.5, l=1, c=1, v=1)]))
        for d in SNAP["instruments"].values():
            self.assertEqual(validation.check_bars(d["daily"]), [])


class Report(unittest.TestCase):
    def test_seven_labelled_pages(self):
        html = to_html(RESULT)
        for i in range(1, 8):
            self.assertTrue(f"Page {i} of 7" in html)
        self.assertTrue("HYPOTHETICAL DESIGN DEMONSTRATION" in html)
        self.assertTrue("NOT ESTABLISHED" in html)
        for s in RESULT["setups"].values():
            self.assertTrue(s["symbol"] in html)
        for bad in (">nan", ">inf"):
            self.assertFalse(bad in html, bad)


if __name__ == "__main__":
    unittest.main()
