# Plyode for coding agents

Plyode keeps what your team has verified about its code: invariants, danger zones,
conventions, how-to recipes and approved skills, each with the file and lines that prove it.
This repository connects your coding agent to it, so that the agent

1. **reads the part it needs before it edits a file**, and
2. **reports what the session learned before it finishes**, so the next session starts with it.

| Agent | What you install | Status |
|---|---|---|
| Claude Code | A plugin: the MCP server, five local hooks, two skills | Ready |
| Codex CLI | The MCP server and four local hooks: [`agents/codex`](agents/codex) | Beta |
| Cursor | The MCP server, local hooks and a rule: [`agents/cursor`](agents/cursor) | Beta |

You need a Plyode account in an organization that has connected at least one repository.

## Claude Code

```bash
claude plugin marketplace add Plyode/agents
```

```bash
claude plugin install plyode@plyode
```

Then, in Claude Code, run `/mcp`, select `plyode` and sign in with your Plyode account. That is
the whole setup. To share it with a team, add `--scope project` to both commands and commit
`.claude/settings.json`; each developer signs in once.

### What happens in a session

| When | What the plugin does |
|---|---|
| The session starts in a git clone | Tells the agent the repository's name and the three calls below. |
| Before the first edit of a file | Reminds the agent to call `get_task_context` for that file. Once per file, 25 files per session at most, and once only while Plyode has not answered (signed out, unreachable). |
| The agent calls Plyode | Remembers which files were covered, so it stops reminding. |
| Before the agent finishes, if it changed files and Plyode answered in this session | Holds the end once and asks for `report_session`, and for `push_memory` only if the session was hard. |

`get_task_context` answers about the files asked and nothing else: the rules that apply to
them, the lessons attached to them, and what else moves with them (callers, importers, the
other repositories that consume the same endpoint or queue). The answer is capped in size on
the server: about 1,200 tokens for one file in our own test session.

`push_memory` is for five situations only: the user corrected the agent, an approach failed
before one worked, served context was wrong, a long search for something that should have been
documented, a non-obvious pitfall. One fact per call. A memory written by an agent is served
to the team as unreviewed until a person confirms it in Plyode.

### What the hooks never do

- **No network.** The hooks open no connection. Only the MCP server talks to Plyode, under
  your own sign-in.
- **No content.** They read tool names and file paths. Not your code, not your prompts.
- **No blocking.** They never deny or rewrite a tool call. Any error exits silently.
- **Nothing from the repository is trusted.** A repository or file name that is not a plain
  name is never quoted to the agent.
- **Nothing outside Plyode's repositories.** Outside a git clone they say nothing. The first
  time Plyode answers that it does not know a repository, the reminders stop for it for a day.

The whole logic is one file, [`plugins/plyode/scripts/plyode_hook.py`](plugins/plyode/scripts/plyode_hook.py),
Python standard library only. Read it.

### Settings

| Variable | Effect |
|---|---|
| `PLYODE_HOOKS=off` | Turns every hook off. The MCP server and the skills stay. |
| `PLYODE_MCP_URL` | The Context URL, if your organization's differs from the default. Yours is in Plyode under **Settings → MCP**. |

State is one small JSON file per session (paths and counters), kept in the plugin's data
directory and deleted after seven days.

### Uninstall

```bash
claude plugin uninstall plyode@plyode
```

## Development

```bash
python3 -m unittest discover -s tests
```

```bash
claude plugin validate . && claude plugin validate plugins/plyode
```

Try the plugin without installing it:

```bash
claude --plugin-dir plugins/plyode
```

## Security

See [`SECURITY.md`](SECURITY.md) for what leaves your machine and how to report a problem.

## License

Apache-2.0. See [`LICENSE`](LICENSE).
