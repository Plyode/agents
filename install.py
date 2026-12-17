#!/usr/bin/env python3
"""Install or remove the Plyode hooks for Codex CLI and Cursor.

    python3 install.py codex            python3 install.py cursor
    python3 install.py codex --remove   python3 install.py cursor --remove

It copies one file, `plyode_hook.py`, to `~/.plyode/`, and adds the Plyode entries to the
agent's own `hooks.json`. Entries that are not Plyode's are never touched, and a file that is
not valid JSON is left alone. Claude Code needs none of this: it installs the plugin.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "plugins" / "plyode" / "scripts" / "plyode_hook.py"
MARK = "plyode_hook.py"


def home() -> Path:
    return Path(os.environ.get("PLYODE_INSTALL_HOME") or Path.home())


def command(handler: str, agent: str) -> str:
    return f'python3 "{home() / ".plyode" / MARK}" {handler} --agent {agent}'


def codex_entries() -> dict[str, list[dict]]:
    def one(handler: str, matcher: str | None = None) -> dict:
        entry: dict = {"hooks": [{"type": "command", "command": command(handler, "codex"), "timeout": 5}]}
        if matcher:
            entry["matcher"] = matcher
        return entry

    return {
        "SessionStart": [one("session-start")],
        "PreToolUse": [one("pre-edit", "apply_patch|Edit|Write")],
        "PostToolUse": [one("post-plyode", "mcp__.*(plyode|ctxlay).*")],
        "Stop": [one("stop")],
    }


def cursor_entries() -> dict[str, list[dict]]:
    def one(handler: str, **extra: object) -> dict:
        return {"command": command(handler, "cursor"), "timeout": 5, **extra}

    return {
        "sessionStart": [one("session-start")],
        # Cursor cannot add context before a tool runs, so the reminder follows the read of
        # the file, which comes before its edit.
        "postToolUse": [one("pre-edit", matcher="Read|Write"), one("post-plyode", matcher="MCP")],
        "postToolUseFailure": [one("tool-failed")],
        "stop": [one("stop", loop_limit=1)],
    }


AGENTS = {
    "codex": (lambda: home() / ".codex" / "hooks.json", codex_entries, {}),
    "cursor": (lambda: home() / ".cursor" / "hooks.json", cursor_entries, {"version": 1}),
}


def is_ours(entry: object) -> bool:
    return MARK in json.dumps(entry)


def apply(agent: str, remove: bool) -> int:
    locate, entries, base = AGENTS[agent]
    target = locate()
    config: dict = dict(base)
    if target.exists():
        try:
            config = json.loads(target.read_text(encoding="utf-8"))
        except ValueError:
            print(f"plyode: {target} is not valid JSON; left untouched.", file=sys.stderr)
            return 1
        if not isinstance(config, dict):
            print(f"plyode: {target} has an unexpected shape; left untouched.", file=sys.stderr)
            return 1
    hooks = config.setdefault("hooks", {})
    for event in list(hooks):
        if isinstance(hooks[event], list):
            hooks[event] = [entry for entry in hooks[event] if not is_ours(entry)]
            if not hooks[event]:
                del hooks[event]
    script = home() / ".plyode" / MARK
    if remove:
        if script.exists():
            script.unlink()
    else:
        for event, added in entries().items():
            hooks.setdefault(event, []).extend(added)
        script.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE, script)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    print(f"plyode: hooks {'removed from' if remove else 'written to'} {target}")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] not in AGENTS:
        print(__doc__)
        return 2
    return apply(argv[1], "--remove" in argv[2:])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
