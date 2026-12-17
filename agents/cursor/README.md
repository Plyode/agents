# Plyode for Cursor

Status: **beta**. The hooks are covered by this repository's tests; they have not yet been
run by us in a live Cursor session. Tell us what you see.

## 1. Add the MCP server

Add this to `~/.cursor/mcp.json` (or `.cursor/mcp.json` in a project), then follow Cursor's
sign-in prompt. Your Context URL is in Plyode under **Settings → MCP**.

```json
{
  "mcpServers": {
    "plyode": { "url": "https://mcp.plyode.ai/mcp/context" }
  }
}
```

## 2. Add the hooks

From a clone of this repository:

```bash
python3 install.py cursor
```

It copies one file to `~/.plyode/plyode_hook.py` and adds Plyode's entries to
`~/.cursor/hooks.json`, next to whatever is already there.

| Cursor event | What it does |
|---|---|
| `sessionStart` | Names the repository and the three Plyode calls. |
| `postToolUse` on a file read | Reminds the agent to call `get_task_context` for that file, once per file. Cursor cannot add context before a tool runs, so the reminder follows the read, which comes before the edit. |
| `postToolUse` on a Plyode tool | Remembers what was already asked. |
| `stop` | Sends one follow-up asking for `report_session`, and `push_memory` if the session was hard. |

If you also use Claude Code, Cursor may load Claude Code's hooks on its own. Install Plyode
for Cursor with the steps above only, so that nothing runs twice.

## 3. Optional: an always-on rule

Copy [`plyode.mdc`](plyode.mdc) to `.cursor/rules/plyode.mdc` in a repository to repeat the
same three calls as a project rule.

## Remove

```bash
python3 install.py cursor --remove
```
