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

    def test_models_and_availability_match_policy(self):
        models = {"luna": "gpt-6-luna", "terra": "gpt-6.1-terra",
                  "sol": "gpt-6.2-sol", "astra": "gpt-6.3-astra"}
        for name, profile in DATA["profiles"].items():
            self.assertEqual(profile["model"], models[profile["family"]])
            self.assertEqual(name, profile["family"] + "_" + profile["effort"])
        self.assertEqual(DATA["cost_policy"]["subscription_astra_divisor"], 2)

    def test_sixteen_allowed_profiles_and_benchmarks(self):
        expected = {
            "luna": ([10, 18, 21, 23], [None, .05, .08, .14], [3, 20, 33, 44]),
            "terra": ([29, 38, 43, 45], [.07, .17, .26, .40], [4, 11, 17, 26]),
            "sol": ([41, 52, 55, 56], [.18, .41, .56, .65], [6, 14, 20, 24]),
            "astra": ([43, 57, 61, 62], [.39, 1.01, 1.95, 2.74], [3, 8, 14, 20]),
        }
        self.assertEqual(len(DATA["profiles"]), 16)
        self.assertEqual(DATA["effort_order"], ["low", "medium", "high", "xhigh"])
        for family, (scores, costs, tokens) in expected.items():
            for i, effort in enumerate(DATA["effort_order"]):
                name = family + "_" + effort
                result = router.resolve(DATA, explicit=name)
                self.assertEqual(result["selected_profile"], name)
                self.assertEqual(result["intelligence_index"], scores[i])
                self.assertEqual(result["benchmark_cost_usd"], costs[i])
                self.assertEqual(result["benchmark_output_tokens_per_task_approx"], 1000 * tokens[i])
                self.assertFalse(result["task_cost_used_for_selection"])

    def test_snapshot(self):
        result = router.resolve(DATA)
        self.assertEqual(result["intelligence_benchmark"], "Artificial Analysis Intelligence Index v5.0.2")
        self.assertEqual(result["intelligence_date"], "2026-12-14")
        self.assertEqual(result["task_cost_snapshot"]["date"], result["intelligence_date"])
        self.assertEqual(result["task_cost_basis"], "current_benchmark")

    def test_luna_low_is_bounded_and_not_free(self):
        result = router.resolve(DATA, workload="bounded", difficulty="mechanical")
        self.assertEqual(result["selected_profile"], "luna_low")
        self.assertIsNone(result["benchmark_cost_usd"])
        self.assertEqual(result["benchmark_cost_precision"], "upper_bound")
        self.assertEqual(result["benchmark_cost_upper_bound_usd"], .01)
        self.assertTrue(result["benchmark_cost_upper_bound_exclusive"])
        self.assertGreater(result["same_usage_relative_tariff"], 0)

    def test_effort_ceiling_and_family_escalation(self):
        for workload, cases in {
            "bounded": {"mechanical": "luna_low", "simple": "luna_medium", "checked": "luna_high",
                        "hard": "luna_xhigh", "demanding": "terra_low"},
            "execution": {"narrow": "terra_low", "routine": "terra_medium", "normal": "terra_high",
                          "subtle": "terra_xhigh", "complex": "sol_medium"},
            "backend": {"routine": "terra_medium", "focused": "sol_low", "intermediate": "sol_medium",
                        "normal": "sol_high", "subtle": "sol_xhigh", "extreme": "astra_high"},
            "heavy": {"entry": "astra_low", "deep": "astra_medium", "high": "astra_high",
                      "exceptional": "astra_xhigh"},
        }.items():
            for difficulty, expected in cases.items():
                with self.subTest(workload=workload, difficulty=difficulty):
                    self.assertEqual(self.choose(workload=workload, difficulty=difficulty), expected)
        self.assertEqual(self.choose(), "sol_high")

    def test_no_max_ultra_persistent_even_if_exposed(self):
        for family in ["luna", "terra", "sol", "astra"]:
            for effort in ["max", "ultra", "persistent"]:
                name = family + "_" + effort
                with self.assertRaisesRegex(ValueError, "disabled"):
                    self.choose(explicit=name, available=[name])
                with self.assertRaises(ValueError):
                    self.choose(available=[name])
                with self.assertRaisesRegex(ValueError, "disabled"):
                    self.choose(difficulty=effort)
        with self.assertRaises(ValueError):
            self.choose(minimum_index=63)

    def test_availability_and_minimum(self):
        self.assertEqual(self.choose(workload="bounded", minimum_index=24), "terra_low")
        self.assertEqual(self.choose(workload="execution", minimum_index=46), "sol_medium")
        self.assertEqual(self.choose(workload="backend", minimum_index=57), "astra_medium")
        self.assertEqual(self.choose(workload="backend", minimum_index=62), "astra_xhigh")
        self.assertEqual(self.choose(workload="execution", minimum_index=22), "terra_high")
        self.assertEqual(self.choose(available=["sol_medium", "astra_medium"]), "astra_medium")
        self.assertEqual(self.choose(workload="heavy", minimum_index=55, available=["sol_high"]), "sol_high")
        for kwargs in (dict(available=[]), dict(available=["sol_medium"]), dict(minimum_index=True),
                       dict(minimum_index=-1), dict(difficulty="typo"), dict(workload="unknown")):
            with self.assertRaises(ValueError):
                self.choose(**kwargs)

    def test_exact_model_and_profile_constraints(self):
        self.assertEqual(self.choose(requested_model="gpt-6.3-astra"), "astra_medium")
        for kwargs in (dict(explicit="astra_low", minimum_index=55),
                       dict(explicit="sol_high", requested_model="gpt-6.3-astra"),
                       dict(explicit="sol_high", available=["astra_medium"]),
                       dict(requested_model="gpt-6.2-astra"), dict(requested_model="gpt-5.6-sol"),
                       dict(requested_model="gpt-6.2-sol", minimum_index=57)):
            with self.assertRaises(ValueError):
                self.choose(**kwargs)

    def test_direct_media_and_gui_no_fallback(self):
        for lane in ["gui", "visual", "multimedia"]:
            for billing in ["api", "credits", "subscription"]:
                result = router.resolve(DATA, workload=lane, billing=billing)
                self.assertEqual(result["model"], "gpt-6.3-astra")
                self.assertEqual(result["effort"], "low" if lane == "visual" else "medium")
            for kwargs in (dict(explicit="sol_high"), dict(available=["sol_xhigh"]),
                           dict(requested_model="gpt-6.2-sol")):
                with self.assertRaises(ValueError):
                    self.choose(workload=lane, **kwargs)
            self.assertEqual(self.choose(workload=lane, difficulty="exceptional"), "astra_xhigh")

    def test_subscription_adjustment_does_not_change_raw_cost(self):
        result = router.resolve(DATA, workload="judgment", difficulty="difficult")
        self.assertEqual(result["selected_profile"], "astra_medium")
        self.assertEqual(result["benchmark_cost_usd"], 1.01)
        self.assertEqual(result["applied_divisor"], 2)
        self.assertEqual(result["adjusted_task_cost_proxy"], .505)
        self.assertEqual(result["same_usage_relative_tariff"], 8)
        self.assertEqual(router.resolve(DATA, explicit="astra_high")["adjusted_task_cost_proxy"], .975)
        self.assertEqual(router.resolve(DATA, explicit="sol_high")["adjusted_task_cost_proxy"], .56)
        self.assertEqual(self.choose(workload="judgment", difficulty="normal"), "sol_medium")

    def test_paid_routes_keep_full_tariff(self):
        for billing in ["api", "credits"]:
            self.assertEqual(self.choose(workload="judgment", billing=billing), "sol_high")
            result = router.resolve(DATA, workload="gui", billing=billing)
            self.assertEqual(result["adjusted_task_cost_proxy"], 1.01)
            self.assertEqual(result["applied_divisor"], 1)
        with self.assertRaises(ValueError):
            self.choose(billing="unknown")

    def test_missing_and_stale_costs_use_consistent_fallback(self):
        for missing in [True, False]:
            data = deepcopy(DATA)
            if missing:
                data["profiles"]["sol_high"]["benchmark_cost_usd"] = None
            else:
                data["task_cost_snapshot"]["date"] = "2026-11-18"
            result = router.resolve(data, workload="judgment")
            self.assertEqual(result["selected_profile"], "sol_high")
            self.assertEqual(result["selection_cost_priority"], "relative_tariff_fallback")
            self.assertFalse(result["task_cost_used_for_selection"])

    def test_short_tie_requires_equal_index_fit_and_price_within_five_percent(self):
        # Synthetic equal scores exercise a future tie. There is no current Sol/Astra tie.
        data = deepcopy(DATA)
        p = data["profiles"]["astra_medium"]
        p.update(intelligence_index=55, benchmark_cost_usd=1.176)

        def select(**kwargs):
            return router.resolve(data, workload="judgment", **kwargs)["selected_profile"]
        self.assertEqual(select(), "sol_high")
        self.assertEqual(select(short_task=True), "astra_medium")
        self.assertEqual(router.resolve(data, short_task=True)["selected_profile"], "sol_high")
        p["benchmark_cost_usd"] = 1.177
        self.assertEqual(select(short_task=True), "sol_high")
        p.update(benchmark_cost_usd=1.14, intelligence_index=57)
        self.assertEqual(select(short_task=True), "sol_high")

    def test_all_baselines_are_reachable_and_respect_floor(self):
        for workload, routes in DATA["routes"].items():
            if workload.startswith("advisor"):
                continue
            for difficulty, baseline in routes.items():
                for billing in ["subscription", "api"]:
                    result = router.resolve(DATA, workload, difficulty, billing=billing)
                    self.assertGreaterEqual(result["intelligence_index"], DATA["profiles"][baseline]["intelligence_index"])
                    self.assertIn(result["effort"], router.ALLOWED_EFFORTS)

    def test_advisor_respects_media_even_with_explicit_requests(self):
        kwargs = dict(mode="advisor", advisor_requested=True, consult_reason="Which detail matters?")
        for workload in ["visual", "gui", "multimedia"]:
            self.assertEqual(self.choose(**kwargs, advisor_fit=workload, difficulty="exceptional"), "astra_xhigh")
            with self.assertRaises(ValueError):
                self.choose(**kwargs, workload=workload, explicit="sol_low")
        with self.assertRaises(ValueError):
            self.choose(**kwargs, explicit="terra_high")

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
