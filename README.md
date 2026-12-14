# Codex agent configuration

Private, portable configuration for the Codex desktop app and CLI. It installs:

- 16 custom-agent profiles covering GPT-6 Luna, GPT-6.1 Terra, GPT-6.2 Sol and GPT-6.3 Astra at Low, Medium, High and XHigh.
- the `route-subagents` personal skill with task-fit, cost-performance, quota, escalation, and fallback rules;
- a managed routing block in the user's global `AGENTS.md`.

The installer leaves `auth.json`, sessions, databases and logs alone. When removing a legacy MCP registration it first backs up the existing `config.toml` locally. Keep backups private.

## Windows quick install

Prerequisites: Git and access to this GitHub repository.

```powershell
gh repo clone Brazzo978/codex-agent-config
Set-Location codex-agent-config
.\install.ps1
.\install.ps1 -Check
```

If GitHub CLI is unavailable, clone the repository with Git and run the same installer.

## macOS or Linux quick install

```sh
gh repo clone Brazzo978/codex-agent-config
cd codex-agent-config
sh ./install.sh
sh ./install.sh --check
```

## Update an existing computer

Updates retire the former local worker. The installers back up and remove its bundled files. If the previous installer registered the bundled MCP bridge, the Codex CLI is needed once to remove that registration. Other servers, standalone applications, model files and task history are left alone.

```powershell
git pull --ff-only
.\install.ps1
```

```sh
git pull --ff-only
sh ./install.sh
```

Restart the Codex desktop app and start a new task after installation or update. Custom-agent types are discovered when a task is created.

## Safety behavior

- Missing managed files are installed.
- Identical files are left untouched.
- Differing managed files are backed up beneath `~/.codex/backups/codex-agent-config/<timestamp>/` before replacement.
- Obsolete files previously managed by this bundle are backed up before removal.
- Other custom agents and skills are not removed.
- Existing global `AGENTS.md` content is preserved outside the managed routing markers.
- `-Check` or `--check` is read-only and exits nonzero if the installed bundle is missing or differs.

If an explicitly requested model or effort is unavailable to the current account or runtime, the router stops instead of silently selecting another profile.

## Routing policy

This version uses the user's Artificial Analysis v5.0.2 snapshot of 14 December 2026. See the [catalog and selection rules](payload/skills/route-subagents/references/model-catalog.md). Only Low through XHigh are available. The router refuses Max, Ultra and Persistent even when explicitly requested. Both installers back up and remove obsolete managed profiles and replace Astra 6.2 with Astra 6.3.

Choose Astra 6.3 directly for media ingestion, visual comparisons and GUI creation. Confirm the original input is accessible to the agent. Sol High is the backend reference. Use Terra for routine implementation and Luna for bounded work. Optional Sol or Astra advice requires a real stall or a direct request. The advisor provides a brief opinion without implementing changes or delegating.

After capability and fit, minimize benchmark task cost. The default subscription estimate divides only Astra by 2. Use `--billing api` or `--billing credits` for unadjusted costs. For short tasks, `--short-task` prefers the stronger family at identical index and fit within 5% of the cheapest. These are configurable estimates. The installer leaves your primary Codex model unchanged.

Check routing decisions without making model calls:

```sh
python payload/skills/route-subagents/scripts/select_profile.py --workload execution --difficulty normal
python payload/skills/route-subagents/scripts/select_profile.py --workload execution --difficulty complex
python payload/skills/route-subagents/scripts/select_profile.py --mode advisor --advisor-fit gui --stalled-on "Both attempted navigation layouts still fail the usability constraint" --consult-reason "Which constraint should I reconsider?"
python -m unittest discover -s payload/skills/route-subagents/tests -p test_route_catalog.py
```

## Ask Codex to install it

On a computer already authenticated to GitHub, give Codex the repository URL and say:

```text
Clone this private repository, inspect its README and installer, run the installer for this operating system, verify it in check mode, then tell me whether I must restart the app.
```
