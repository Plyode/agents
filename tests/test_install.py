"""Tests for install.py: it must add and remove Plyode's entries and nothing else."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

INSTALL = Path(__file__).resolve().parents[1] / "install.py"


class InstallCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)

    def run_install(self, *args: str) -> int:
        return subprocess.run(
            [sys.executable, str(INSTALL), *args],
            capture_output=True,
            env={**os.environ, "PLYODE_INSTALL_HOME": str(self.home)},
            check=False,
        ).returncode

    def test_codex_keeps_existing_hooks_and_is_idempotent(self) -> None:
        target = self.home / ".codex" / "hooks.json"
        target.parent.mkdir()
        theirs = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "other-tool stop"}]}]}}
        target.write_text(json.dumps(theirs))
        self.assertEqual(self.run_install("codex"), 0)
        self.assertEqual(self.run_install("codex"), 0)
        hooks = json.loads(target.read_text())["hooks"]
        self.assertEqual(len(hooks["Stop"]), 2)
        self.assertEqual(hooks["Stop"][0], theirs["hooks"]["Stop"][0])
        self.assertEqual(len(hooks["PreToolUse"]), 1)
        self.assertTrue((self.home / ".plyode" / "plyode_hook.py").exists())
        self.assertEqual(self.run_install("codex", "--remove"), 0)
        self.assertEqual(json.loads(target.read_text()), theirs)
        self.assertFalse((self.home / ".plyode" / "plyode_hook.py").exists())

    def test_cursor_writes_a_versioned_file(self) -> None:
        self.assertEqual(self.run_install("cursor"), 0)
        config = json.loads((self.home / ".cursor" / "hooks.json").read_text())
        self.assertEqual(config["version"], 1)
        self.assertEqual(config["hooks"]["stop"][0]["loop_limit"], 1)
        self.assertIn("--agent cursor", config["hooks"]["sessionStart"][0]["command"])

    def test_a_broken_file_is_left_alone(self) -> None:
        target = self.home / ".cursor" / "hooks.json"
        target.parent.mkdir()
        target.write_text("{broken")
        self.assertEqual(self.run_install("cursor"), 1)
        self.assertEqual(target.read_text(), "{broken")


if __name__ == "__main__":
    unittest.main()
