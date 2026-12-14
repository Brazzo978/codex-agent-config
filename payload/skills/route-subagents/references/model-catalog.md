# Routing catalog · 14 December 2026

The [machine-readable catalog](routing-data.json) transcribes the user's Artificial Analysis Intelligence Index v5.0.2 charts. Cells show index / benchmark USD per task / approximate output tokens including reasoning.

| Family | Low | Medium | High | XHigh |
|---|---|---|---|---|
| Luna 6 | 10 / <0.01 / 3k | 18 / 0.05 / 20k | 21 / 0.08 / 33k | 23 / 0.14 / 44k |
| Terra 6.1 | 29 / 0.07 / 4k | 38 / 0.17 / 11k | 43 / 0.26 / 17k | 45 / 0.40 / 26k |
| Sol 6.2 | 41 / 0.18 / 6k | 52 / 0.41 / 14k | 55 / 0.56 / 20k | 56 / 0.65 / 24k |
| Astra 6.3 | 43 / 0.39 / 3k | 57 / 1.01 / 8k | 61 / 1.95 / 14k | 62 / 2.74 / 20k |

The router offers only these 16 profiles. Refuse Max, Ultra and Persistent even on explicit requests. The availability snapshot records runtime capabilities separately from the allowed profiles. Never infer a score above 62.

## How to choose

1. Check availability, allowed effort and input requirements. For visual ingestion, visual differences, audio/video and GUI creation, require Astra 6.3 even in advisor mode. Check actual attachment access separately. If a capability is missing, report it.
2. Honor exact compatible profile requests. Otherwise the workload and difficulty give a baseline index. A requested minimum can only raise it. Keep the highest applicable fit tier among capable available candidates. No under-floor substitution.
3. Prefer Luna for deterministic bounded work and Terra for execution. Backend defaults to Sol High, with Terra preferred for narrow or routine work. Specialized heavy work prefers Astra. General judgment can compare Sol and Astra directly. Use a larger eligible family if the floor exceeds a smaller family's XHigh. Extreme reasoning and backend work start at Astra High.
4. Minimize task cost at the best fit. For included Standard usage, divide Astra alone by **2**. The official [roughly 3× increase](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex) compares Astra generations. The chosen divisor is a conservative heuristic, not a measured cross-model quota conversion. Paid credits and API use full benchmark prices. Do not apply a second token adjustment. Luna Low retains its exclusive upper bound for ranking. Missing or stale cost data falls back to nominal relative rates adjusted for the same billing policy.
5. On short tasks only, prefer the stronger family if index and fit match and costs are within 5% of the cheapest. The family order is Astra, Sol, Terra, Luna. The threshold is configurable under `cost_policy`. Different scores never qualify for this exception.

For general reasoning at floor 55, Astra Medium scores 57 at 0.505 adjusted units versus Sol High at 0.56. On API or credits Sol High wins at 0.56 versus 1.01. Backend-specific fit still favors Sol High. The catalog contains no allowed Sol/Astra pair with identical index in this snapshot.
