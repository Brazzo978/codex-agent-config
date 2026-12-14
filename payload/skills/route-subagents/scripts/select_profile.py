#!/usr/bin/env python3
"""Resolve execution or an optional bounded advisor; no model calls."""
from __future__ import annotations

import argparse
import json
from math import isclose, isfinite
from pathlib import Path


DEFAULT_CATALOG = Path(__file__).resolve().parents[1] / "references" / "routing-data.json"


def task_cost_basis(data):
    """Keep cost provenance separate from the current intelligence benchmark."""
    snapshot = data.get("task_cost_snapshot", {})
    if (snapshot.get("benchmark") == data["benchmark"]
            and snapshot.get("date") == data["intelligence_snapshot"]["date"]
            and snapshot.get("status") == "current"):
        return "current_benchmark"
    if snapshot and data.get("cost_policy", {}).get("allow_historical_task_cost_proxy", False):
        return "historical_proxy"
    return "unavailable"


def reported_task_cost(profile):
    """Use a displayed upper bound conservatively without inventing an exact cost."""
    cost = profile.get("benchmark_cost_usd")
    if cost is not None:
        return cost, "reported_value"
    upper_bound = profile.get("benchmark_cost_upper_bound_usd")
    if upper_bound is not None:
        return upper_bound, "upper_bound"
    return None, "unavailable"


ALLOWED_EFFORTS = ("low", "medium", "high", "xhigh")


def resolve(
    data, workload="backend", difficulty="default", minimum_index=None,
    explicit=None, requested_model=None, available=None,
    mode="execute", consult_reason=None, advisor_fit="general",
    stalled_on=None, advisor_requested=False, billing="subscription", short_task=False,
):
    if mode not in {"execute", "advisor"} or billing not in {"subscription", "api", "credits"}:
        raise ValueError("Invalid mode or billing context.")
    required = data["astra_required"]
    if workload not in data["routes"] or workload.startswith("advisor"):
        raise ValueError(f"Unknown or internal workload: {workload}")
    if mode == "advisor":
        if not isinstance(consult_reason, str) or not consult_reason.strip():
            raise ValueError("Provide one concrete question for the advisor.")
        if not advisor_requested and (not isinstance(stalled_on, str) or not stalled_on.strip()):
            raise ValueError("Automatic advice requires an observed stall after focused attempts.")
        if advisor_fit not in {"general", "heavy", *required}:
            raise ValueError(f"Unknown advisor fit: {advisor_fit}")
        if workload not in required:
            if advisor_fit in required:
                workload = advisor_fit
            else:
                workload = "advisor_heavy" if advisor_fit == "heavy" or workload == "heavy" else "advisor"

    profiles = data["profiles"]
    exposed = set(profiles) if available is None else set(available)
    if minimum_index is not None and (type(minimum_index) is not int or minimum_index < 0):
        raise ValueError("Minimum index must be a nonnegative integer.")
    if requested_model is not None and requested_model not in {p["model"] for p in profiles.values()}:
        raise ValueError(f"Explicit model is unavailable: {requested_model}")
    blocked = {"max", "ultra", "persistent"}
    if difficulty.lower() in blocked or (explicit and explicit.split("_")[-1].lower() in blocked):
        raise ValueError("Max, Ultra and Persistent are disabled for subagents, even on request.")
    if explicit is not None and (explicit not in profiles or explicit not in exposed):
        raise ValueError(f"Explicit profile is unavailable: {explicit}")

    routes = data["routes"][workload]
    if difficulty not in routes:
        raise ValueError(f"Unknown difficulty for {workload}: {difficulty}")
    # Exact requests replace inferred defaults, but never override a hard constraint.
    baseline = None if explicit is not None else routes[difficulty]
    floor = max(minimum_index or 0, profiles[baseline]["intelligence_index"] if baseline else 0)
    fits = data["fit"][workload]
    if workload == "backend" and difficulty in {"narrow", "routine"}:
        fits = data["backend_routine_fit"]

    policy = data["cost_policy"]
    divisor = policy["subscription_astra_divisor"] if billing == "subscription" else 1
    if not isfinite(divisor) or divisor < 1:
        raise ValueError("Invalid subscription divisor.")
    basis = task_cost_basis(data)
    weights = data["account_pricing"]["same_usage_relative_tariff"]

    def factor(profile):
        return divisor if profile["family"] == "astra" else 1

    def adjusted_cost(profile):
        cost = reported_task_cost(profile)[0]
        if basis == "unavailable" or cost is None:
            return None
        return cost / factor(profile)

    eligible = {}
    for name, p in profiles.items():
        family = p["family"]
        if name not in exposed or p["effort"] not in ALLOWED_EFFORTS:
            continue
        if explicit is not None and explicit != name:
            continue
        if requested_model is not None and requested_model != p["model"]:
            continue
        if workload in required and family != "astra":
            continue
        if mode == "advisor" and family not in {"sol", "astra"}:
            continue
        fit = fits.get(family, 0)
        if explicit is not None:
            fit = 1
        if fit and p["intelligence_index"] is not None and p["intelligence_index"] >= floor:
            eligible[name] = fit
    if not eligible:
        raise ValueError(f"No compatible exposed Low–XHigh profile for {workload} at floor {floor}. "
                         "Check model, media requirements and availability. No substitution.")

    best_fit = max(eligible.values())
    candidates = [name for name, fit in eligible.items() if fit == best_fit]
    # Avoid mixing benchmark dollars and tariff weights when a quote is missing.
    comparable = all(adjusted_cost(profiles[n]) is not None for n in candidates)

    def rank(name):
        p = profiles[name]
        cost = adjusted_cost(p) if comparable else weights[p["family"]] / factor(p)
        return cost, ALLOWED_EFFORTS.index(p["effort"]), -p["intelligence_index"], name

    name = min(candidates, key=rank)
    priority = "adjusted_benchmark_task_cost" if comparable else "relative_tariff_fallback"
    reason = "Minimum cost at the best fit and required capability."
    if explicit is not None:
        priority = "exact_request"
        reason = "Exact compatible profile requested."
    elif short_task and comparable:
        # Only compare to the cheapest candidate, never chain near-ties.
        winner = profiles[name]
        limit = rank(name)[0] * (1 + policy["short_tie_percent"] / 100)
        peers = [n for n in candidates
                 if profiles[n]["intelligence_index"] == winner["intelligence_index"]
                 and profiles[n]["benchmark_cost_usd"] is not None
                 and winner["benchmark_cost_usd"] is not None
                 and (rank(n)[0] <= limit or isclose(rank(n)[0], limit))]
        if len(peers) > 1:
            order = policy["short_tie_preference"]
            name = min(peers, key=lambda n: (order.index(profiles[n]["family"]), rank(n)))
            reason = "Short task with equal fit and index within the cost tolerance. Preferred stronger family."

    profile = profiles[name]
    selected = {
        "mode": mode,
        "selected_profile": name,
        "model": profile["model"],
        "effort": profile["effort"],
        "baseline_profile": baseline,
        "minimum_index": floor,
        "intelligence_index": profile["intelligence_index"],
        "intelligence_benchmark": data["benchmark"],
        "intelligence_date": data["intelligence_snapshot"]["date"],
        "benchmark_cost_usd": profile["benchmark_cost_usd"],
        "benchmark_cost_upper_bound_usd": profile.get("benchmark_cost_upper_bound_usd"),
        "benchmark_cost_upper_bound_exclusive": profile.get("benchmark_cost_upper_bound_exclusive", False),
        "benchmark_cost_precision": reported_task_cost(profile)[1],
        "benchmark_output_tokens_per_task_approx": profile.get("benchmark_output_tokens_per_task_approx"),
        "workload": workload,
        "billing": billing,
        "applied_divisor": factor(profile),
        "adjusted_task_cost_proxy": adjusted_cost(profile),
        "short_task": short_task,
        "task_cost_snapshot": data.get("task_cost_snapshot"),
        "task_cost_basis": task_cost_basis(data),
        "selection_cost_priority": priority,
        "task_cost_used_for_selection": explicit is None and comparable,
        "same_usage_relative_tariff": data["account_pricing"]["same_usage_relative_tariff"][profile["family"]],
        "selection_reason": reason,
        "cost_caveat": "Task-cost USD keeps its benchmark/date and source rounding or upper bound. It is not a prediction of user task charges or Codex quota.",
    }
    if mode == "advisor":
        selected["consult_reason"] = consult_reason.strip()
        selected["stalled_on"] = stalled_on.strip() if isinstance(stalled_on, str) else None
        selected["explicit_user_requested_advice"] = bool(advisor_requested)
        selected["advisor_contract"] = data["advisor"]["contract"]
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--mode", choices=["execute", "advisor"], default="execute")
    parser.add_argument("--workload", default="backend", help="backend, bounded, execution, judgment, heavy, visual, multimedia or gui")
    parser.add_argument("--difficulty", default="default")
    parser.add_argument("--minimum-index", type=int)
    parser.add_argument("--explicit", help="Exact exposed profile; bypass optimization.")
    parser.add_argument("--model", dest="requested_model", help="Restrict selection to this exact model ID.")
    parser.add_argument("--available", nargs="+", help="Exposed profile names. Omit to use all installed catalog profiles.")
    parser.add_argument("--billing", choices=["subscription", "api", "credits"], default="subscription")
    parser.add_argument("--short-task", action="store_true", help="Break near-ties at the same fit and index.")
    parser.add_argument("--consult-reason", help="The concrete decision or uncertainty a short second opinion can resolve.")
    parser.add_argument("--stalled-on", help="Observed non-convergence: what failed, what was tried, and relevant evidence.")
    parser.add_argument("--advisor-requested", action="store_true", help="Only when the user explicitly requests a second opinion; permits advice without a prior stall.")
    parser.add_argument("--advisor-fit", choices=["general", "heavy", "gui", "visual", "multimedia"], default="general",
                        help="Heavy requires a real need for Astra's specialized end-to-end/design fit.")
    args = parser.parse_args()
    data = json.loads(args.catalog.read_text(encoding="utf-8"))
    try:
        options = vars(args).copy()
        options.pop("catalog")
        selected = resolve(data, **options)
    except ValueError as exc:
        parser.exit(2, f"Routing failed: {exc}\n")
    print(json.dumps(selected, indent=2))


if __name__ == "__main__":
    main()
