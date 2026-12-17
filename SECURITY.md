# Security

## What leaves your machine

Nothing leaves it through the hooks: they open no network connection.

What your agent sends to Plyode goes through the Plyode MCP server, under your own sign-in
(OAuth) or your organization's token, and is visible in the agent's tool calls:

| Call | What it carries |
|---|---|
| `get_repo_context`, `list_skills`, `get_skill` | The repository name (`owner/name`), a skill name. |
| `get_task_context` | The repository name and repo-relative file paths. Optionally a task type and a one-line task description written by the agent. No file content. |
| `report_session` | The repository name, an outcome, optional duration and token counts. |
| `push_memory` | One or two sentences written by the agent, the paths they are about, and which of five signals triggered it. Needs a signed-in person; an organization token cannot write. |

`push_memory` text is written by a model. The plugin tells it never to include a secret, a
credential or personal data, and Plyode serves such a memory as unreviewed until a person
reviews it in Plyode's context graph.

## What the hooks store

One JSON file per session in the plugin's data directory: the repository name, the
repo-relative paths the agent edited or asked about, and counters. No file content, no
prompt, no absolute path. Files older than seven days are deleted at the next session start.

## Reporting a vulnerability

Write to support@plyode.ai. Please do not open a public issue for a vulnerability. We answer
within two working days.
