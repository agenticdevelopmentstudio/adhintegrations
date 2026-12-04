#!/usr/bin/env python3
"""Tests for phase8_leftovers.py: a leftover CAN fail the check, and history cannot.

Fake adhsdk checkouts are made with `git init` in a temp dir. Covered: a moved
name exits 1 and prints path:line; a clean tree exits 0; recipe history, docs/
and CHANGELOG.md are skipped; word boundaries (HubMailBridgeX and
@adh-sdk/shipr-foo are not hits); a path that is not a git checkout exits 2.

pytest-style functions with plain asserts.
Run: pytest tools/phase8_leftovers_test.py   or   python3 tools/phase8_leftovers_test.py"""
from __future__ import annotations

import contextlib
import importlib.util
import inspect
import io
import subprocess
import sys
import tempfile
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


def test_hit_exits_1_with_location():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp), {
            "project.yml": "targets:\n  - target: AgenticDeveloperHubSDKIntegrations\n",
            "clean.ts": "export const x = 1;\n",
        })
        code, out = run(repo)
        assert code == 1
        assert out.strip() == "project.yml:2:  - target: AgenticDeveloperHubSDKIntegrations"


def test_clean_tree_exits_0():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp), {"clean.ts": "import { x } from '@adh-features/products';\n"})
        code, out = run(repo)
        assert code == 0
        assert out == ""


def test_history_docs_and_changelog_are_skipped():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp), {
            "cookbook/a/versions/1.0.0/overview.md": "uses @adh-sdk/hub-mail\n",
            "docs/notes.md": "AgenticDeveloperHubSDKMail moved\n",
            "packages/x/CHANGELOG.md": "dropped @adh-sdk/data/integrations\n",
        })
        assert run(repo) == (0, "")


def test_word_boundaries():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp), {
            "a.swift": "import AgenticDeveloperHubSDKHubMailBridgeX\n",
            "b.ts": "import '@adh-sdk/shipr-foo';\n",
        })
        assert run(repo) == (0, "")


def test_each_moved_name_is_found():
    names = [
        "AgenticDeveloperHubSDKMail", "AgenticDeveloperHubSDKHubMail", "AgenticDeveloperHubSDKHubMailBridge",
        "@adh-sdk/integrations", "@adh-sdk/adh-billing", "@adh-sdk/adh-products",
        "@adh-sdk/adh-site-homes", "@adh-sdk/data/integrations", "packages/data/src/integrations/x.ts",
    ]
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp), {f"f{i}.txt": f"{name}\n" for i, name in enumerate(names)})
        code, out = run(repo)
        assert code == 1
        assert len(out.splitlines()) == len(names)


def test_not_a_checkout_exits_2():
    with tempfile.TemporaryDirectory() as tmp:
        code, out = run(Path(tmp) / "missing")
        assert code == 2
        assert out == ""


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_") and inspect.isfunction(f)]
    for test in tests:
        test()
        print(f"ok {test.__name__}")
