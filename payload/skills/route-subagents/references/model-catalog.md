# Route catalog — 18 November 2026

The authoritative numeric source is [routing-data.json](routing-data.json). Scores, task costs, total benchmark costs and approximate output tokens come from the user's charts dated **2026-11-18**, **Artificial Analysis Intelligence Index v5.0.1** (nine evaluations). Task costs now match the intelligence snapshot; the old historical cost proxy is disabled.

## Current intelligence

| Effort | GPT-6 Luna | GPT-6.1 Terra | GPT-6.2 Sol | GPT-6.2 Astra |
|---|---:|---:|---:|---:|
| Low | 10 | 29 | 41 | 46 |
| Medium | 18 | 38 | 53 | 57 |
| High | 21 | 42 | 55 | 60 |
| XHigh | 23 | 45 | 56 | 62 |
| Max | 28 | 51 | 57 | 62 |

Non-reasoning variants remain outside the bundle. The local Codex model catalog supports Low through Max for Luna and Low through Ultra for the other three models. Luna Ultra is not installed; an explicit request for it must stop as unavailable. Ultra has no score or task cost in the supplied benchmark.

## Current task costs and prices

| Effort | Luna USD/task | Terra USD/task | Sol USD/task | Astra USD/task |
|---|---:|---:|---:|---:|
| Low | **<0.01** | 0.07 | 0.18 | 0.66 |
| Medium | 0.04 | 0.17 | 0.41 | 1.62 |
| High | 0.07 | 0.26 | 0.56 | 2.07 |
| XHigh | 0.10 | 0.40 | 0.65 | 2.52 |
| Max | 0.15 | 0.96 | 1.01 | 4.00 |

Luna is inexpensive, not free. Its Low cost is only an upper bound; do not convert it to zero or invent an exact value. The resolver exposes the bound separately and uses it conservatively when ranking equal tariffs. All task metrics keep source rounding and provenance.

| Model | Input USD / million | Output USD / million | Cache discount | Relative nominal tariff |
|---|---:|---:|---:|---:|
| Luna | 0.10 | 0.50 | 90% | 0.1 |
| Terra | 1.00 | 5.00 | 95% | 1 |
| Sol | 2.00 | 10.00 | 95% | 2 |
| Astra | 8.00 | 40.00 | 95% | 8 |

The user's cross-family policy is decisive: **after equal task fit and sufficient capability, prefer Terra over Sol for its half nominal tariff**. Benchmark task costs compare efforts only within equal tariffs. Token volume and cache mix affect actual totals; the tariffs and benchmark USD are not a conversion to Codex credits or a forecast of a user's bill.

Approximate output-token totals are stored for context, not used to raise effort or override the tariff policy. For example, the source shows roughly 60k output tokens per task for Terra Max and 14k for Sol Medium. They have different intelligence scores (51 and 53); task fit and the required floor still determine eligibility.

## Selection

1. Honor an exact exposed profile and effort. An explicit model restricts optimization to its family. Stop if unavailable.
2. Classify the workload as bounded, execution, judgment, or justified heavy specialized work. A small known-file edit may be bounded; repository exploration is execution.
3. Take the chosen workload/difficulty baseline's current score as the capability floor. Optional minimum-index requirements may raise it, never lower it.
4. Exclude unavailable, incompatible, under-floor, and gated profiles. Astra XHigh/Max and all supported Ultra profiles are explicit-only. Sol Max needs a demonstrated indivisible extreme need or an explicit request.
5. Keep the highest eligible fit tier. Luna suits bounded work; Terra and Sol may have equal fit for execution or judgment. Astra has a distinct natural fit only for exceptionally difficult specialized workflows or advisory blockers.
6. Compare nominal tariffs, then source-reported task costs within equal tariffs, then sufficient effort. A reported upper bound remains a bound in all output. Never divide intelligence by cost.
7. Report an unmet requirement if no profile qualifies. Do not silently lower the floor or activate a specialized Astra fit without a reason.

The resolver [select_profile.py](../scripts/select_profile.py) performs no network or model calls.

## Default route examples

| Work | Floor | Profile |
|---|---:|---|
| Mechanical bounded extraction | 10 | `luna_low` |
| Simple transformation or summary | 18 | `luna_medium` |
| Familiar bounded checks | 21 | `luna_high` |
| Hard bounded deterministic work | 23 | `luna_xhigh` |
| Demanding bounded task | 28 | `luna_max` |
| Narrow repository execution | 29 | `terra_low` |
| Routine implementation | 38 | `terra_medium` |
| Normal execution / moderate judgment | 42 | `terra_high` |
| Subtle execution | 45 | `terra_xhigh` |
| Complex execution | 51 | `terra_max` |
| Consequential judgment | 53 | `sol_medium` |
| Difficult judgment | 55 | `sol_high` |
| Exceptional ambiguity / risk | 56 | `sol_xhigh` |
| Demonstrated indivisible extreme need | 57 | `sol_max` |
| Exceptionally difficult specialized workflow | 46 | `astra_low` |
| Specialized workflow requiring depth beyond Low | 57 | `astra_medium` |
| Specialized workflow requiring depth beyond Medium | 60 | `astra_high` |

At floor 51, Terra Max wins on tariff when it fits; at floor 53, Terra no longer qualifies and Sol Medium is eligible. If Terra Max is unavailable, the floor-51 execution fallback is now Sol Medium rather than Sol XHigh. Explicit profile requests remain exact.

## Advisor after a real stall

Read [advisor-mode.md](advisor-mode.md) only when focused attempts fail to resolve a concrete blocker or the user directly requests a second opinion. Ordinary uncertainty, a GUI mention and initial planning do not trigger advice. Automatic advisor mode requires the observed stall and one precise question, and returns a brief read-only, non-delegating contract.

General advice uses Sol Low/Medium, with more effort only when needed. Exceptionally difficult specialized advice may use Astra Low/Medium/High. Its family can differ from the executor's; the primary retains execution, judgment and verification.
