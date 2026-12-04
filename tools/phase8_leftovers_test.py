#!/usr/bin/env python3
"""Tests for phase8_leftovers.py: a leftover CAN fail the check, and history cannot.

Fake adhsdk checkouts are made with `git init` in a temp dir. Covered: a moved
name exits 1 and prints path:line; every moved name, its `Tests` target
included, is found; a clean tree exits 0; recipe version copies, recipe
history parts, change-history rows, docs/ and CHANGELOG.md (at the root and
nested) are skipped; names that only start like a moved one are not hits; a
path that is not a git checkout exits 2.

Run: python3 -m unittest tools/phase8_leftovers_test.py   or   python3 tools/phase8_leftovers_test.py
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "phase8_leftovers_under_test", Path(__file__).resolve().parent / "phase8_leftovers.py"
)
pl = importlib.util.module_from_spec(_SPEC)
sys.modules["phase8_leftovers_under_test"] = pl
_SPEC.loader.exec_module(pl)

GIT_ID = ["-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false"]


def make_repo(root: Path, files: dict[str, str]) -> Path:
    repo = root / "adhsdk"
    for rel, text in files.items():
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    subprocess.run(["git", *GIT_ID, "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", *GIT_ID, "-C", str(repo), "commit", "-q", "-m", "init"], check=True)
    return repo


def run(repo: Path) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = pl.main(["--adhsdk", str(repo)])
    return code, out.getvalue()


class LeftoversTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_hit_exits_1_with_location(self) -> None:
        repo = make_repo(self.root, {
            "project.yml": "targets:\n  - target: AgenticDeveloperHubSDKIntegrations\n",
            "clean.ts": "export const x = 1;\n",
        })
        self.assertEqual(run(repo), (1, "project.yml:2:  - target: AgenticDeveloperHubSDKIntegrations\n"))

    def test_clean_tree_exits_0(self) -> None:
        repo = make_repo(self.root, {"clean.ts": "import { x } from '@adh-features/products';\n"})
        self.assertEqual(run(repo), (0, ""))

    def test_history_docs_and_changelogs_are_skipped(self) -> None:
        repo = make_repo(self.root, {
            "cookbook/a/versions/1.0.0/overview.md": "uses @adh-sdk/hub-mail\n",
            "cookbook/a/history.md": "| 1.0.1 | 2026-12-04 | M | dropped @adh-sdk/adh-products |\n",
            "cookbook/a.md": "# A\n\n| 1.0.1 | 2026-12-04 | M | dropped @adh-sdk/adh-products |\n",
            "docs/notes.md": "AgenticDeveloperHubSDKMail moved\n",
            "CHANGELOG.md": "dropped @adh-sdk/hub-mail\n",
            "packages/x/CHANGELOG.md": "dropped @adh-sdk/data/integrations\n",
        })
        self.assertEqual(run(repo), (0, ""))

    def test_prose_naming_a_moved_package_is_a_hit(self) -> None:
        repo = make_repo(self.root, {"cookbook/a.md": "The row lives in `@adh-sdk/adh-products`.\n"})
        code, out = run(repo)
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("cookbook/a.md:1:"))

    def test_longer_names_are_not_hits(self) -> None:
        repo = make_repo(self.root, {
            "a.swift": "import AgenticDeveloperHubSDKHubMailBridgeX\n",
            "b.ts": "import '@adh-sdk/shipr-foo';\n",
        })
        self.assertEqual(run(repo), (0, ""))

    def test_each_moved_name_is_found(self) -> None:
        names = [
            "AgenticDeveloperHubSDKIntegrations", "AgenticDeveloperHubSDKMail", "AgenticDeveloperHubSDKHubMail",
            "AgenticDeveloperHubSDKHubMailBridge", "AgenticDeveloperHubSDKIntegrationsTests",
            "AgenticDeveloperHubSDKHubMailTests", "AgenticDeveloperHubSDKHubMailBridgeTests",
            "@adh-sdk/integrations", "@adh-sdk/hub-mail", "@adh-sdk/adh-billing", "@adh-sdk/adh-products",
            "@adh-sdk/adh-site-homes", "@adh-sdk/shipr", "@adh-sdk/data/integrations",
            "packages/data/src/integrations/x.ts",
        ]
        repo = make_repo(self.root, {f"f{i}.txt": f"{name}\n" for i, name in enumerate(names)})
        code, out = run(repo)
        self.assertEqual(code, 1)
        self.assertEqual(len(out.splitlines()), len(names))

    def test_not_a_checkout_exits_2(self) -> None:
        self.assertEqual(run(self.root / "missing"), (2, ""))


if __name__ == "__main__":
    unittest.main()
