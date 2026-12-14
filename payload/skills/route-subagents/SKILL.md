---
name: route-subagents
description: Route explicit or useful Codex delegation to Luna 6, Terra 6.1, Sol 6.2 or Astra 6.3 by capability, fit and cost. Choose Astra directly for media, visual comparisons and GUI creation. Use optional advice only on a real stall or a direct request.
---

# Route Subagents

Use only Low, Medium, High and XHigh. Refuse Max, Ultra and Persistent even on request. Do not bypass these limits with a generic agent or a model override. Honor an exact compatible exposed profile. An explicit model restricts the family. Stop on incompatibility or unavailability.

## Select the workload before comparing costs

- `visual` covers photo/screenshot ingestion, visual differences, rendering and layout inspection. Use Astra Low for focused comparisons.
- `multimedia` covers direct audio/video and combined media understanding. `gui` covers UI design and creation. Both default to Astra Medium. For all three workloads require GPT-6.3 Astra. Check access to the original input and report missing capabilities. An incidental attachment alone is insufficient. Assign independent backend work by its own requirements.
- `backend` defaults to Sol High for logic, services and debugging. Choose narrow/routine for well-defined Terra work, focused/intermediate for smaller Sol jobs, subtle/exceptional for Sol XHigh. Use extreme for work that previously required Sol Max, now Astra High.
- `bounded` uses Luna for mechanical and isolated tasks. `execution` uses Terra for repository work, tests and implementation. Move to a larger family when four efforts cannot meet the floor. Length alone does not increase effort.
- `judgment` compares qualifying profiles for reasoning and synthesis. Use `heavy` when Astra has a specialized advantage. XHigh is available to every family when needed.

Read [model-catalog.md](references/model-catalog.md) and [routing-data.json](references/routing-data.json) or run the offline resolver. Use `--available` with the actual exposed names, `--explicit` for an exact profile, `--model` for an exact ID, and `--minimum-index` to raise the floor. The resolver does not spawn agents.

```sh
python <skill-dir>/scripts/select_profile.py --workload backend
python <skill-dir>/scripts/select_profile.py --workload visual --short-task
python <skill-dir>/scripts/select_profile.py --workload judgment --difficulty difficult --billing api
```

Among best-fit candidates meeting the baseline, minimize task cost. Default `--billing subscription` estimates Standard included quota by dividing Astra's benchmark cost by 2. Use `--billing api` or `--billing credits` for unadjusted costs. Only use `--short-task` for brief tasks where fit is undecided. At equal index and fit within 5% of the cheapest, prefer Astra over Sol, then Terra, then Luna.

Use `task_name=<scope>_<model_code>_<effort_code>` with `l/t/s/a` and `l/m/h/xh`. Keep ownership bounded and verify the integrated result.

## Advisor after a real stall

Read [advisor-mode.md](references/advisor-mode.md) when focused attempts fail or the user requests advice directly. Never consult routinely. Pass `--mode advisor --stalled-on "attempts and failure" --consult-reason "one question"`. Only a direct request permits `--advisor-requested` without a stall. Use `--advisor-fit gui`, `visual` or `multimedia` to preserve an Astra requirement. Ask for one short opinion without edits, implementation or delegation.
