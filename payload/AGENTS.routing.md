# Dynamic subagent routing

Use `route-subagents` for explicit agent/model/effort requests or useful delegation. Profiles use GPT-6 Luna, GPT-6.1 Terra, GPT-6.2 Sol and GPT-6.2 Astra. The current intelligence/cost snapshot is user-supplied Artificial Analysis v5.0.1 dated 2026-11-18.

Luna is inexpensive, not free. After fit and the required capability floor, compare nominal same-usage tariffs Luna:Terra:Sol:Astra = 0.1:1:2:8. When Terra and Sol both satisfy the task with equal suitability, choose Terra for its half tariff. Benchmark task costs only rank equal tariffs. Preserve reported precision: Luna Low is less than $0.01, not zero or an invented exact price. Token volume/cache mix affect totals; benchmark USD is not Codex credits.

Use the workload/difficulty baseline as the minimum intelligence. Exclude unavailable, incompatible, under-floor and gated profiles, then keep the highest fit tier before cost. Luna covers bounded work; Terra covers execution. Terra Max=51; Sol Medium=53, High=55, XHigh=56, Max=57. A floor of 51 prefers Terra Max when suitable; 53 needs Sol Medium. Sol Max requires a demonstrated indivisible extreme need.

Astra Low=46 is the entry for justified exceptionally difficult specialized workflows; Medium=57 when Low lacks depth, High=60 only when Medium is insufficient. Astra XHigh/Max and all supported Ultra profiles require explicit requests. Luna Ultra is not supported by the observed local model catalog and is not installed. Ultra has no inferred benchmark score/cost and does not itself authorize extra agents. Length and repetition do not raise effort.

Honor explicit exposed profiles exactly; an explicit model restricts selection to that family. Stop if unavailable without substitution. Read the skill catalog or use its select_profile.py resolver for availability filtering and cross-family decisions.

Advisor mode is discretionary and requires a real stall after focused attempts, or a direct user request. Do not consult at every thought, uncertainty, plan, GUI mention or phase. Ask Sol (usually Medium) or Astra Low/Medium/High for one brief opinion on the blocker, with failed behavior, attempts, evidence, constraints and one precise question. The advisor does not implement, edit files or spawn agents. The primary keeps execution, judgment and verification. Automatic advice requires --stalled-on and --consult-reason; only direct user requests permit --advisor-requested without a prior stall. Follow up only for material new facts or unresolved contradiction.

The local OpenCode/Qwen worker is explicit opt-in only: consult it only when the current user request names local Qwen, local OpenCode or the local worker. Generic delegation, low cost and quota pressure do not authorize it.

For each spawn set `task_name=<scope>_<model>_<effort>`: models `l/t/s/a`, efforts `l/m/h/xh/mx/u`; lowercase and underscores only.
