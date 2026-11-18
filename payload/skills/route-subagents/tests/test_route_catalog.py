"""Behavioral regressions for the static fit and installed profile contract."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import tomllib
import unittest

SKILL = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("select_profile", SKILL / "scripts" / "select_profile.py")
router = importlib.util.module_from_spec(spec)
spec.loader.exec_module(router)
DATA = json.loads((SKILL / "references" / "routing-data.json").read_text(encoding="utf-8"))


class RouteTests(unittest.TestCase):
    def choose(self, **kwargs):
        return router.resolve(DATA, **kwargs)["selected_profile"]

    def test_bounded_tasks_compare_nonzero_costs(self):
        expected = {"mechanical": "luna_low", "simple": "luna_medium", "checked": "luna_high",
                    "hard": "luna_xhigh", "demanding": "luna_max"}
        for difficulty, name in expected.items():
            with self.subTest(difficulty=difficulty):
                self.assertEqual(self.choose(workload="bounded", difficulty=difficulty), name)

    def test_paid_frontier_uses_task_cost_and_capability(self):
        cases = {"narrow": "terra_low", "routine": "terra_medium", "normal": "terra_high",
                 "subtle": "terra_xhigh", "complex": "terra_max"}
        for difficulty, name in cases.items():
            with self.subTest(difficulty=difficulty):
                self.assertEqual(self.choose(workload="execution", difficulty=difficulty), name)
        self.assertEqual(self.choose(workload="execution", minimum_index=42), "terra_high")
        self.assertEqual(self.choose(workload="judgment", difficulty="difficult"), "sol_high")
        self.assertEqual(self.choose(workload="judgment", difficulty="exceptional"), "sol_xhigh")

    def test_cost_preference_does_not_lower_floor_or_override_scope(self):
        self.assertEqual(self.choose(workload="bounded", minimum_index=41), "terra_high")
        self.assertEqual(self.choose(workload="execution", difficulty="narrow"), "terra_low")
        # A caller cannot lower the execution default floor of 42.
        chosen = router.resolve(DATA, workload="execution", minimum_index=22)
        self.assertEqual(chosen["minimum_index"], 42)
        self.assertEqual(chosen["selected_profile"], "terra_high")

    def test_terra_max_remains_a_valid_availability_fallback(self):
        available = {name for name in DATA["profiles"] if not name.startswith("sol_")}
        self.assertEqual(self.choose(workload="execution", difficulty="complex", available=available), "terra_max")

    def test_execution_falls_back_to_new_sol_medium_when_terra_is_unavailable(self):
        available = set(DATA["profiles"]) - {"terra_max"}
        self.assertEqual(self.choose(workload="execution", difficulty="complex", available=available), "sol_medium")

    def test_no_silent_underfloor_or_astra_fallback(self):
        with self.assertRaises(ValueError):
            self.choose(workload="execution", minimum_index=58)
        with self.assertRaises(ValueError):
            self.choose(available={"luna_max", "astra_low", "astra_medium"})

    def test_max_and_ultra_gates(self):
        with self.assertRaises(ValueError):
            self.choose(workload="judgment", difficulty="extreme")
        self.assertEqual(self.choose(workload="judgment", difficulty="extreme", allow_sol_max=True), "sol_max")
        for family in ["terra", "sol", "astra"]:
            self.assertEqual(self.choose(explicit=family + "_ultra"), family + "_ultra")

    def test_explicit_requests_remain_exact(self):
        self.assertEqual(self.choose(explicit="terra_max"), "terra_max")
        self.assertEqual(self.choose(explicit="sol_low"), "sol_low")
        self.assertEqual(self.choose(explicit="astra_low"), "astra_low")
        with self.assertRaises(ValueError):
            self.choose(explicit="terra_max", available={"sol_medium"})
        self.assertEqual(self.choose(workload="execution", difficulty="complex", requested_model="gpt-6.1-terra"), "terra_max")
        self.assertEqual(self.choose(requested_model="gpt-6.2-astra"), "astra_low")
        with self.assertRaises(ValueError):
            self.choose(requested_model="gpt-5.6-terra")

    def test_heavy_specialized_workflows_use_minimum_sufficient_astra(self):
        self.assertEqual(self.choose(workload="heavy"), "astra_low")
        self.assertEqual(self.choose(workload="heavy", difficulty="deep"), "astra_medium")
        self.assertEqual(self.choose(workload="heavy", minimum_index=48), "astra_medium")
        self.assertEqual(self.choose(workload="heavy", minimum_index=52), "astra_medium")
        # Naming Astra alone does not unlock XHigh/Max.
        with self.assertRaises(ValueError):
            self.choose(requested_model="gpt-6.2-astra", minimum_index=61)
        self.assertEqual(self.choose(explicit="astra_high"), "astra_high")

    def test_execution_does_not_request_an_advisor(self):
        selected = router.resolve(DATA, workload="execution")
        self.assertEqual(selected["mode"], "execute")
        self.assertNotIn("advisor_contract", selected)

    def test_automatic_advice_requires_an_actual_stall(self):
        with self.assertRaises(ValueError):
            self.choose(mode="advisor", consult_reason="I am uncertain about the layout")
        with self.assertRaises(ValueError):
            self.choose(mode="advisor", consult_reason="Choose a design", stalled_on=" ")
        with self.assertRaises(ValueError):
            self.choose(mode="advisor", stalled_on="The same failure remains after focused fixes")
        with self.assertRaises(ValueError):
            self.choose(workload="advisor")

    def test_stalled_advisor_is_bounded_and_uses_sol_by_default(self):
        kwargs = dict(mode="advisor", consult_reason="What cause should I check next?",
                      stalled_on="The bug persists after both plausible fixes; logs contradict the hypothesis.")
        self.assertEqual(self.choose(**kwargs), "sol_medium")
        self.assertEqual(self.choose(**kwargs, difficulty="narrow"), "sol_low")
        selected = router.resolve(DATA, **kwargs)
        self.assertFalse(selected["advisor_contract"]["may_edit_files"])
        self.assertFalse(selected["advisor_contract"]["may_spawn_agents"])
        self.assertEqual(selected["advisor_contract"]["default_max_words"], 250)
        self.assertIn("bug persists", selected["stalled_on"])

    def test_heavy_stalled_advisor_uses_minimum_sufficient_astra(self):
        kwargs = dict(mode="advisor", advisor_fit="heavy",
                      consult_reason="How can this interaction satisfy the conflicting constraints?",
                      stalled_on="Both concrete GUI approaches failed keyboard navigation and layout constraints.")
        self.assertEqual(self.choose(**kwargs), "astra_low")
        self.assertEqual(self.choose(**kwargs, difficulty="deep"), "astra_medium")
        self.assertEqual(self.choose(**kwargs, minimum_index=52), "astra_medium")

    def test_direct_user_advice_request_can_precede_a_stall(self):
        self.assertEqual(self.choose(mode="advisor", advisor_requested=True,
                                     consult_reason="The user explicitly requested a second opinion"), "sol_medium")


    def test_v501_score_transcription_and_luna_nonzero_cost_bound(self):
        expected = {"luna": [10, 18, 21, 23, 28], "terra": [29, 38, 42, 45, 51],
                    "sol": [41, 53, 55, 56, 57], "astra": [46, 57, 60, 62, 62]}
        for family, scores in expected.items():
            actual = [DATA["profiles"][family + "_" + effort]["intelligence_index"]
                      for effort in ["low", "medium", "high", "xhigh", "max"]]
            self.assertEqual(actual, scores)
        self.assertFalse(DATA["cost_policy"]["luna_is_free"])
        self.assertGreater(DATA["account_pricing"]["same_usage_relative_tariff"]["luna"], 0)
        for effort in ["low", "medium", "high", "xhigh", "max"]:
            value, precision = router.reported_task_cost(DATA["profiles"]["luna_" + effort])
            self.assertGreater(value, 0)

    def test_current_intelligence_and_costs_share_the_november_snapshot(self):
        selected = router.resolve(DATA, workload="execution", difficulty="complex")
        self.assertEqual(selected["minimum_index"], 51)
        self.assertEqual(selected["selected_profile"], "terra_max")
        self.assertEqual(selected["intelligence_index"], 51)
        self.assertEqual(selected["intelligence_benchmark"], "Artificial Analysis Intelligence Index v5.0.1")
        self.assertEqual(selected["intelligence_date"], "2026-11-18")
        self.assertEqual(selected["task_cost_basis"], "current_benchmark")
        self.assertEqual(selected["task_cost_snapshot"]["date"], "2026-11-18")
        self.assertEqual(selected["task_cost_snapshot"]["benchmark"], "Artificial Analysis Intelligence Index v5.0.1")

    def test_disabling_historical_proxy_uses_tariff_and_sufficient_effort(self):
        data = deepcopy(DATA)
        data["cost_policy"]["allow_historical_task_cost_proxy"] = False
        data["task_cost_snapshot"].update(benchmark="Artificial Analysis Intelligence Index v5.0", date="2026-10-28", status="historical")
        selected = router.resolve(data, workload="execution", difficulty="complex")
        self.assertEqual(selected["selected_profile"], "terra_max")
        self.assertEqual(selected["task_cost_basis"], "unavailable")
        self.assertFalse(selected["task_cost_used_for_selection"])
        self.assertEqual(router.resolve(data, workload="bounded")["selected_profile"], "luna_max")

    def test_matching_current_costs_can_rank_efforts_within_same_tariff(self):
        data = deepcopy(DATA)
        data["cost_policy"]["allow_historical_task_cost_proxy"] = False
        data["task_cost_snapshot"].update(benchmark=data["benchmark"], date="2026-11-18", status="current")
        data["profiles"]["terra_high"]["benchmark_cost_usd"] = 0.25
        data["profiles"]["terra_xhigh"]["benchmark_cost_usd"] = 0.12
        selected = router.resolve(data, workload="execution", difficulty="normal")
        self.assertEqual(selected["selected_profile"], "terra_xhigh")
        self.assertEqual(selected["task_cost_basis"], "current_benchmark")
        self.assertTrue(selected["task_cost_used_for_selection"])

    def test_terra_wins_equal_index_even_when_sol_has_lower_task_cost_proxy(self):
        data = deepcopy(DATA)
        data["profiles"]["sol_medium"]["intelligence_index"] = 51
        selected = router.resolve(data, workload="execution", difficulty="complex",
                                  available={"terra_max", "sol_medium"})
        self.assertEqual(data["profiles"]["terra_max"]["intelligence_index"],
                         data["profiles"]["sol_medium"]["intelligence_index"])
        self.assertGreater(data["profiles"]["terra_max"]["benchmark_cost_usd"],
                           data["profiles"]["sol_medium"]["benchmark_cost_usd"])
        self.assertEqual(selected["selected_profile"], "terra_max")
        self.assertEqual(selected["same_usage_relative_tariff"], 1)

    def test_luna_low_bound_is_preserved_in_selection_and_output(self):
        p = DATA["profiles"]["luna_low"]
        self.assertIsNone(p["benchmark_cost_usd"])
        self.assertEqual(p["benchmark_cost_upper_bound_usd"], 0.01)
        self.assertTrue(p["benchmark_cost_upper_bound_exclusive"])
        selected = router.resolve(DATA, workload="bounded", difficulty="mechanical")
        self.assertEqual(selected["selected_profile"], "luna_low")
        self.assertIsNone(selected["benchmark_cost_usd"])
        self.assertEqual(selected["benchmark_cost_precision"], "upper_bound")
        self.assertEqual(selected["benchmark_cost_upper_bound_usd"], 0.01)
        self.assertTrue(selected["task_cost_used_for_selection"])

    def test_current_prices_and_rounded_metrics_are_transcribed(self):
        expected_costs = {"luna": [None, .04, .07, .10, .15],
                          "terra": [.07, .17, .26, .40, .96],
                          "sol": [.18, .41, .56, .65, 1.01],
                          "astra": [.66, 1.62, 2.07, 2.52, 4.00]}
        for family, values in expected_costs.items():
            actual = [DATA["profiles"][family + "_" + e]["benchmark_cost_usd"]
                      for e in ["low", "medium", "high", "xhigh", "max"]]
            self.assertEqual(actual, values)
        self.assertEqual(DATA["profiles"]["luna_max"]["benchmark_output_tokens_per_task_approx"], 75000)
        self.assertEqual(DATA["profiles"]["terra_max"]["benchmark_output_tokens_per_task_approx"], 60000)
        self.assertEqual(DATA["profiles"]["sol_medium"]["benchmark_output_tokens_per_task_approx"], 14000)
        self.assertEqual(DATA["account_pricing"]["same_usage_relative_tariff"]["astra"], 8)

    def test_new_sol_capability_starts_where_terra_cannot_meet_floor(self):
        self.assertEqual(self.choose(workload="execution", minimum_index=51), "terra_max")
        self.assertEqual(self.choose(workload="execution", minimum_index=53), "sol_medium")
        self.assertEqual(self.choose(workload="execution", minimum_index=55), "sol_high")
        self.assertEqual(self.choose(workload="execution", minimum_index=56), "sol_xhigh")
        self.assertEqual(self.choose(workload="judgment", difficulty="normal"), "sol_medium")

    def test_unsupported_luna_ultra_and_old_model_ids_stop(self):
        self.assertNotIn("luna_ultra", DATA["profiles"])
        with self.assertRaises(ValueError):
            self.choose(explicit="luna_ultra")
        for model in ["gpt-6.1-sol", "gpt-6-astra"]:
            with self.assertRaises(ValueError):
                self.choose(requested_model=model)

    def test_heavy_fit_uses_sol_fallback_only_with_required_capability(self):
        available = set(DATA["profiles"]) - {"astra_medium", "astra_high"}
        self.assertEqual(self.choose(workload="heavy", minimum_index=55, available=available), "sol_high")
        with self.assertRaises(ValueError):
            self.choose(workload="heavy", minimum_index=61)

    def test_astra_high_is_implicit_only_when_its_capability_and_fit_are_needed(self):
        self.assertEqual(self.choose(workload="heavy", difficulty="high"), "astra_high")
        self.assertEqual(self.choose(workload="heavy", minimum_index=58), "astra_high")
        self.assertEqual(self.choose(workload="heavy", minimum_index=57), "astra_medium")
        self.assertEqual(self.choose(workload="heavy"), "astra_low")
        self.assertEqual(self.choose(requested_model="gpt-6.2-astra", minimum_index=60), "astra_high")
        with self.assertRaises(ValueError):
            self.choose(workload="execution", minimum_index=60)

    def test_astra_high_advice_preserves_the_real_stall_gate_and_short_contract(self):
        kwargs = dict(mode="advisor", advisor_fit="heavy", difficulty="high",
                      consult_reason="Which constraint is defeating the attempted GUI approaches?")
        with self.assertRaises(ValueError):
            self.choose(**kwargs)
        selected = router.resolve(DATA, **kwargs,
                                  stalled_on="Both focused layout fixes still break keyboard navigation.")
        self.assertEqual(selected["selected_profile"], "astra_high")
        self.assertFalse(selected["advisor_contract"]["may_edit_files"])
        self.assertFalse(selected["advisor_contract"]["may_spawn_agents"])

    def test_astra_xhigh_max_and_ultra_stay_explicit_only(self):
        with self.assertRaises(ValueError):
            self.choose(workload="heavy", minimum_index=61)
        for effort in ["xhigh", "max", "ultra"]:
            self.assertTrue(DATA["profiles"]["astra_" + effort]["explicit_only"])
            self.assertEqual(self.choose(explicit="astra_" + effort), "astra_" + effort)

    def test_payload_matches_numeric_catalog(self):
        agents = SKILL.parents[1] / "agents"
        files = list(agents.glob("*.toml"))
        self.assertEqual(len(files), DATA["expected_agent_count"])
        seen = set()
        for path in files:
            parsed = tomllib.loads(path.read_text(encoding="utf-8"))
            name = parsed["name"]
            self.assertNotIn(name, seen)
            seen.add(name)
            expected = DATA["profiles"][name]
            self.assertEqual(parsed["model"], expected["model"])
            self.assertEqual(parsed["model_reasoning_effort"], expected["effort"])
            self.assertIn(parsed["model_reasoning_effort"], DATA["availability_snapshot"]["supported_efforts"][parsed["model"]])
            self.assertTrue(parsed["description"])
            self.assertTrue(parsed["developer_instructions"])
        self.assertEqual(seen, set(DATA["profiles"]))


if __name__ == "__main__":
    unittest.main()
