---
name: route-subagents
description: Choose Luna 6, Terra 6.1, or Sol 6.2 by task fit and cost. Astra 6.2 Low/Medium/High cover exceptional workflows or stalled-task advice; Astra XHigh/Max and Ultra require explicit requests.
---

# Route Subagents

Honor an explicitly named exposed model/profile and effort exactly; stop if unavailable. Otherwise keep task fit and required capability above cost. Luna is inexpensive, not free. If Terra and Sol both satisfy the task with equal fit, prefer Terra for its half nominal tariff.

## Select a profile

Read [references/model-catalog.md](references/model-catalog.md) for the fit and [references/routing-data.json](references/routing-data.json) for authoritative values. The current snapshot is Artificial Analysis v5.0.1 dated 2026-11-18; scores and costs match.

- **Bounded:** clear transformations, summaries, known-file edits and deterministic checks -> Luna. Use Low mechanically, Medium for simple work, High for familiar checks, XHigh for hard bounded work, Max for demanding bounded work.
- **Execution:** repository exploration, implementation, tests, review or debugging -> Terra. Low for narrow work, Medium for routine execution, High normally, XHigh for subtle work, Max for complex work.
- **Judgment:** use the minimum sufficient capability for unresolved alternatives, competing explanations or consequential synthesis. Moderate judgment can use Terra High; ordinary consequential judgment starts at Sol Medium, then High/XHigh when needed. Sol Max requires demonstrated indivisible extreme need.
- **Heavy specialized work:** exceptionally difficult cross-system or cross-disciplinary work where Astra's fit matters -> Astra Low; Medium when Low lacks depth, High only when Medium is insufficient.

The baseline profile establishes the capability floor. Filter availability, fit and gates first, then compare nominal tariffs Luna:Terra:Sol:Astra = 0.1:1:2:8. Compare reported benchmark task costs only within equal tariffs. Terra Max scores 51; Sol Medium scores 53, so a requirement of 53 needs Sol rather than Terra. Length and repetitive volume change batching, not family or effort.

Luna Low's reported cost is **less than $0.01**, not zero or an exact estimate. Other costs and output-token metrics retain source rounding; they are not predictions of Codex quota or user charges.

Use the bundled resolver for cross-family choices, gates or availability:

```text
python <skill-dir>/scripts/select_profile.py --workload execution --difficulty normal
```

`--available` supplies exposed profile names. `--minimum-index` only raises the baseline floor. `--model` restricts a model; `--explicit` honors an exact profile. `--allow-sol-max` requires demonstrated indivisible extreme need.

Astra XHigh/Max and supported Ultra profiles require explicit requests. Luna Ultra is unsupported in the observed local model catalog and is not installed; stop if requested. Ultra has no inferred benchmark score or cost and does not by itself authorize more agents.

For native spawns use `task_name=<scope>_<model_code>_<effort_code>`: models `l/t/s/a`, efforts `l/m/h/xh/mx/u`. Keep bounded ownership and final verification/synthesis with the primary.

## Advisor after a real stall

The executor normally works independently. It may consult Sol or Astra only when focused attempts are failing to resolve a concrete bug, unexplained behavior or difficult GUI/design blocker, or when the user directly requests advice.

Do not consult at each thought, ordinary uncertainty, initial plan, GUI mention or phase. Read [references/advisor-mode.md](references/advisor-mode.md) when warranted. Sol Medium is usual; Low can suffice for a narrow modest blocker. Astra Low/Medium/High are available for exceptionally difficult specialized blockers.

Send what failed, what was tried, relevant evidence/constraints and one precise question. Ask for a short opinion; the advisor does not implement, edit files or delegate. The primary retains execution, the decision and verification.

Use `--mode advisor --stalled-on "attempts and observed failure" --consult-reason "one question"`. `--advisor-fit heavy` enables Astra's specialized lane; Medium needs depth beyond Low; High needs depth beyond Medium. Only a direct user request permits `--advisor-requested` without a prior stall. Start with one consultation; follow up only for material new facts or unresolved contradictions.

## Local OpenCode worker

This lane is explicit opt-in only. Enter it only when the current user request names local Qwen, local OpenCode or the local worker. Generic delegation, low cost and native quota pressure do not authorize it.

When explicitly requested, read [references/local-worker.md](references/local-worker.md). Pass the authorized workspace, explicit files and bounded outcome to `local_opencode_worker.start_task`; use Low for deterministic execution, Medium for bounded judgment, XHigh only for exceptional difficulty/risk. Preserve task/session IDs, inspect progress with bounded waits, and verify the result. Omit timeout unless a hard limit is required. Use the bundled script only when MCP is unavailable.
