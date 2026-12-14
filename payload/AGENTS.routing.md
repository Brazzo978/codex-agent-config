# Dynamic subagent routing

Use `route-subagents` for explicit agent/model/effort requests and useful delegation. Resolve against exposed profiles with the skill's `scripts/select_profile.py` or its catalog. Use only GPT-6 Luna, GPT-6.1 Terra, GPT-6.2 Sol and GPT-6.3 Astra at Low, Medium, High or XHigh. Refuse Max, Ultra and Persistent even on explicit requests. Never bypass these limits with overrides or a generic agent. Honor allowed exact requests and model restrictions, or stop if unavailable or incompatible.

Route by the work the agent must actually do. Send media ingestion (audio, video, photos), visual comparisons and GUI creation directly to Astra 6.3. Use Low for focused inspection, Medium for normal GUI or multimedia, High for difficult cases and XHigh for exceptional ones. Verify the agent can access the original media. If it cannot, report the limitation. An incidental attachment or purely textual backend change requires no visual analysis.

Sol High is the backend reference. Prefer Sol for backend logic and debugging, Terra for well-scoped routine implementation and tests, Luna for bounded deterministic work. Use the cheapest sufficient effort. Escalate beyond XHigh by moving to a capable larger family within the same ceiling. Never substitute below the capability floor. For general reasoning compare Sol and Astra by fit and cost. Extreme work that would require Sol Max goes to Astra High when available.

Use the supplied Artificial Analysis v5.0.2 snapshot of 2026-12-14. After compatibility, capability and best fit, minimize benchmark cost per task. For included Standard quota only, divide Astra's cost by 2 as a conservative estimate. For API and purchased credits use original costs. Never discount output twice. Only on short, unresolved ties with identical fit and index and costs within 5% of the cheapest, prefer the stronger family (Astra, Sol, Terra, Luna). These figures are proxies. Luna Low costs less than $0.01.

Advice is optional. Only after a real stall despite focused attempts, or a direct request, ask one Sol or Astra advisor one brief question with evidence, attempts and constraints. GUI and media advice requires Astra. The advisor does not edit, implement or delegate. The primary decides and verifies. Follow up only with material new facts or an unresolved contradiction.

The local OpenCode/Qwen worker is explicit opt-in only when the current request names local Qwen, local OpenCode or the local worker. Generic delegation and quota pressure do not authorize it.

For each spawn use `task_name=<scope>_<model>_<effort>` with model codes `l/t/s/a`, effort codes `l/m/h/xh`, lowercase and underscores only.
