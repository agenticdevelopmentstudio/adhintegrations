#!/usr/bin/env python3
"""Generate packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj.

project.yml names adhsdk's Xcode project through one variable, ${ADHSDK_ROOT},
so any build graph sees one path to adhsdk. This script picks that path,
exports it relative to the project directory, and runs xcodegen:

- inside a consumer's `external/` (this repo's parent directory is named
  `external`) whose sibling `adhsdk` holds the adhsdk Xcode project, it is
  that sibling: the consumer's own adhsdk;
- otherwise it is this repo's own `external/adhsdk` submodule.

A sibling without the Xcode project never wins: that would be a dangling path.

Usage:
    python3 tools/xcgen.py [--repo PATH]

--repo  the adhintegrations checkout; defaults to the one holding this script
        (a seam for tests).

Prints `ADHSDK_ROOT=<value>`, then returns xcodegen's exit code.
Exit 2 when neither candidate holds the adhsdk Xcode project, or xcodegen is
not installed.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ADHSDK_XCODEPROJ_REL = Path(
    "packages/apple/AgenticDeveloperHubSDK/AgenticDeveloperHubSDK.xcodeproj"
)
PROJECT_DIR_REL = Path("packages/apple/ADHIntegrations")
DEFAULT_REPO = Path(__file__).resolve().parent.parent


class AdhsdkNotFound(Exception):
    """Neither the consumer's sibling adhsdk nor this repo's submodule holds
    the adhsdk Xcode project."""


def _holds_xcodeproj(candidate: Path) -> bool:
    return (candidate / ADHSDK_XCODEPROJ_REL).is_dir()


def resolve_adhsdk_root(repo_root: Path) -> Path:
    """The absolute adhsdk checkout project.yml should reference."""
    repo_root = repo_root.resolve()
    if repo_root.parent.name == "external":
        sibling = repo_root.parent / "adhsdk"
        if _holds_xcodeproj(sibling):
            return sibling
    own = repo_root / "external" / "adhsdk"
    if _holds_xcodeproj(own):
        return own
    raise AdhsdkNotFound(
        "no adhsdk Xcode project at %s or %s"
        % (repo_root.parent / "adhsdk" / ADHSDK_XCODEPROJ_REL, own / ADHSDK_XCODEPROJ_REL)
    )


def adhsdk_root_for_project(repo_root: Path, project_dir: Path) -> str:
    """resolve_adhsdk_root, relative to project_dir (the value of ADHSDK_ROOT)."""
    return os.path.relpath(resolve_adhsdk_root(repo_root), project_dir.resolve())


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, default=DEFAULT_REPO)
    args = parser.parse_args(argv)

    repo_root = args.repo.resolve()
    project_dir = repo_root / PROJECT_DIR_REL
    try:
        value = adhsdk_root_for_project(repo_root, project_dir)
    except AdhsdkNotFound as error:
        print("xcgen: %s; run `git submodule update --init external/adhsdk`" % error,
              file=sys.stderr)
        return 2

    print("ADHSDK_ROOT=%s" % value, flush=True)
    env = dict(os.environ, ADHSDK_ROOT=value)
    try:
        completed = subprocess.run(
            ["xcodegen", "generate", "--spec", "project.yml"], cwd=project_dir, env=env
        )
    except FileNotFoundError:
        print("xcgen: xcodegen is not installed (brew install xcodegen)", file=sys.stderr)
        return 2
    return completed.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
