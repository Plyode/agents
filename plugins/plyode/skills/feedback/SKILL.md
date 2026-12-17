---
name: feedback
description: Report a coding session to Plyode and hand over what it learned, so the next session starts with it. Use before finishing a task that changed files in a repository connected to Plyode, or right after the user corrects you, an approach fails, the served context turns out wrong, or a non-obvious pitfall costs time.
---

# Report the session, and what it learned

The team's context improves from real sessions. Two tools on the Plyode MCP server (`plyode`)
carry that, and they are not the same thing.

## `report_session`: once, at the end

Call it once before your final answer, with the repository and the outcome. It records that the
session happened. It carries no lesson.

## `push_memory`: only if the session was hard

Call it only when one of these happened. Pass the matching `signal`:

| `signal` | When |
|---|---|
| `user_correction` | The user corrected you. |
| `failed_attempt` | An approach failed before one worked. |
| `context_contradicted` | Context Plyode served was wrong. Pass `contradicts_node_id` with the id of that entry. |
| `long_search` | You searched long for something that should have been documented. |
| `trap` | A non-obvious pitfall cost you time. |

If none happened, push nothing. An easy session has nothing to teach, and a memory nobody
needed is noise for the next agent.

## What a good memory looks like

- **One fact per call**, in one or two sentences, naming the files it is about in `paths`.
- **What the next agent must know**, not what you did. "`OrderTotals.recompute` must run
  inside the order's transaction, or a concurrent refund reads a stale total" is a memory.
  "Fixed the totals bug" is not.
- **Nothing Plyode already served** in this session.
- **Never a secret**, a credential, a personal detail or a customer's data.
- **Never a task summary.**

A memory pushed by an agent is served to the team as unreviewed until a person confirms it.
Write it so that a person can check it against the code in a minute.
