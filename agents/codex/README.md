# Plyode for Codex CLI

Status: **beta**. The hooks are covered by this repository's tests; they have not yet been
run by us in a live Codex session. Tell us what you see.

## 1. Add the MCP server

Add this to `~/.codex/config.toml` (or `.codex/config.toml` in a trusted project). Your
Context URL is in Plyode under **Settings → MCP**.

```toml
[mcp_servers.plyode]
url = "https://mcp.plyode.ai/mcp/context"
```

Then sign in:

```bash
codex mcp login plyode
```

## 2. Add the hooks

From a clone of this repository:

```bash
python3 install.py codex
```

It copies one file to `~/.plyode/plyode_hook.py` and adds four entries to
`~/.codex/hooks.json`, next to whatever is already there. Codex asks you to review and trust
new hooks: run `/hooks` in Codex once.

| Codex event | What it does |
|---|---|
| `SessionStart` | Names the repository and the three Plyode calls. |
| `PreToolUse` on a patch | Reminds the agent to call `get_task_context` for the files the patch changes, once per file. |
| `PostToolUse` on a Plyode tool | Remembers what was already asked. |
| `Stop` | Holds the end once and asks for `report_session`, and `push_memory` if the session was hard. |

## Remove

```bash
python3 install.py codex --remove
```
