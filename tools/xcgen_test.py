#!/usr/bin/env python3
"""Tests for xcgen.py — above all, that ADHSDK_ROOT never dangles.

Inside a consumer's external/, the sibling adhsdk wins only when it holds the
adhsdk Xcode project; otherwise the repo's own submodule does; with neither,
the script exits 2 instead of generating a broken reference.

pytest-style functions with plain asserts.
Run: pytest tools/xcgen_test.py   or   python3 tools/xcgen_test.py"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "xcgen_under_test", Path(__file__).resolve().parent / "xcgen.py"
)
xcgen = importlib.util.module_from_spec(_SPEC)
sys.modules["xcgen_under_test"] = xcgen
_SPEC.loader.exec_module(xcgen)


def make_adhsdk(root: Path, with_xcodeproj: bool = True) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    if with_xcodeproj:
        (root / xcgen.ADHSDK_XCODEPROJ_REL).mkdir(parents=True)
    return root


def make_repo(root: Path) -> Path:
    (root / xcgen.PROJECT_DIR_REL).mkdir(parents=True)
    return root


def test_own_submodule():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp) / "adhintegrations")
        own = make_adhsdk(repo / "external" / "adhsdk")
        assert xcgen.resolve_adhsdk_root(repo) == own.resolve()
        value = xcgen.adhsdk_root_for_project(repo, repo / xcgen.PROJECT_DIR_REL)
        assert value == "../../../external/adhsdk"


def test_sibling_in_consumer_external():
    with tempfile.TemporaryDirectory() as tmp:
        external = Path(tmp) / "consumer" / "external"
        repo = make_repo(external / "adhintegrations")
        sibling = make_adhsdk(external / "adhsdk")
        make_adhsdk(repo / "external" / "adhsdk")
        assert xcgen.resolve_adhsdk_root(repo) == sibling.resolve()
        value = xcgen.adhsdk_root_for_project(repo, repo / xcgen.PROJECT_DIR_REL)
        assert value == "../../../../adhsdk"


def test_sibling_without_xcodeproj_falls_back_to_own_submodule():
    with tempfile.TemporaryDirectory() as tmp:
        external = Path(tmp) / "consumer" / "external"
        repo = make_repo(external / "adhintegrations")
        make_adhsdk(external / "adhsdk", with_xcodeproj=False)
        own = make_adhsdk(repo / "external" / "adhsdk")
        assert xcgen.resolve_adhsdk_root(repo) == own.resolve()
        value = xcgen.adhsdk_root_for_project(repo, repo / xcgen.PROJECT_DIR_REL)
        assert value == "../../../external/adhsdk"


def test_neither_exits_2():
    with tempfile.TemporaryDirectory() as tmp:
        external = Path(tmp) / "consumer" / "external"
        repo = make_repo(external / "adhintegrations")
        make_adhsdk(external / "adhsdk", with_xcodeproj=False)
        make_adhsdk(repo / "external" / "adhsdk", with_xcodeproj=False)
        assert xcgen.main(["--repo", str(repo)]) == 2
        assert not (repo / xcgen.PROJECT_DIR_REL / "ADHIntegrations.xcodeproj").exists()


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in sorted(globals().items()) if name.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn()
        except AssertionError as error:
            failed += 1
            print(f"FAIL {name}: {error}")
    print(f"{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
