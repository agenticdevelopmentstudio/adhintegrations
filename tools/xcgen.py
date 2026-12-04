#!/usr/bin/env python3
"""Generate packages/apple/ADHIntegrations/ADHIntegrations.xcodeproj.

project.yml names adhsdk through one variable, ${ADHSDK_ROOT}, so any build
graph sees one path to adhsdk. This script picks that path, checks that
everything project.yml references outside this repo is there, exports
ADHSDK_ROOT relative to the project directory, and runs xcodegen.

project.yml is the one list of what it references: every `path:` that starts
with ${ADHSDK_ROOT}/ or ${HOME}/ is read from it, so a reference added there is
checked here without a second list to keep in step.

ADHSDK_ROOT is:

- inside a consumer's `external/` (this repo's parent directory is named
  `external`), that consumer's sibling `adhsdk`, when it holds every
  ${ADHSDK_ROOT}/ path project.yml references (the SDK project, the hub client
  project, the SharedRuntime package): the consumer's own adhsdk;
- otherwise this repo's own `external/adhsdk` submodule, on the same condition.

A candidate missing any of them never wins: that would be a dangling path.

A consumer whose adhsdk is neither of those (olyloapp's is nested inside
agenticpersonatoolkit's `external/`) passes `--adhsdk-root PATH`. That path,
relative to the current directory, is then the only candidate: the siblings and
this repo's submodule are never looked at, and when it lacks a referenced path
the script exits 2 as it does when no candidate wins. Without the flag a second
adhsdk would enter that consumer's build graph, and Xcode refuses two paths to
the same AgenticDeveloperHubSDK.xcodeproj ("Multiple commands produce").

Then, before xcodegen runs:

- every ${HOME}/ path (the machine's shared Swift package folder,
  ~/Library/Developer/SharedPackages) must exist; the missing ones are listed
  with the command that installs them (the externalpackages repo);
- when project.yml references adhsdk's AgenticDeveloperHubClient, that
  project's generated sources (git-ignored in adhsdk) must exist; when they do
  not, this script runs adhsdk's own generator,
  packages/apple/AgenticDeveloperHubClient/scripts/generate.py, which writes
  them into adhsdk's git-ignored output and changes no tracked file.

Usage:
    python3 tools/xcgen.py [--repo PATH] [--adhsdk-root PATH] [--version]

--repo         the adhintegrations checkout; defaults to the one holding this
               script (a seam for tests).
--adhsdk-root  the adhsdk checkout to use, relative to the current directory;
               replaces the candidate list above.
--version      prints `xcgen.py <adhintegrations version>` and exits 0.

Prints `ADHSDK_ROOT=<value>`, then returns xcodegen's exit code.
Exit 2 when no candidate (or the --adhsdk-root path) holds everything
project.yml references under ADHSDK_ROOT, a shared package is missing, the hub
client's sources cannot be generated, or xcodegen is not installed.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Callable

PROJECT_DIR_REL = Path("packages/apple/ADHIntegrations")
PROJECT_YML = "project.yml"
DEFAULT_REPO = Path(__file__).resolve().parent.parent

# `path: ${VAR}/rest` in project.yml, for the two roots outside this repo.
_REFERENCE_RE = re.compile(r"^\s*path:\s*\$\{(ADHSDK_ROOT|HOME)\}/(\S+?)\s*$")

# adhsdk's generated hub API client: the project, its generator and the files
# the generator writes (adhsdk git-ignores them).
HUB_CLIENT_REL = Path("packages/apple/AgenticDeveloperHubClient")
HUB_CLIENT_GENERATOR_REL = HUB_CLIENT_REL / "scripts" / "generate.py"
HUB_CLIENT_GENERATED_REL = (
    HUB_CLIENT_REL / "Sources" / "Generated" / "Client.swift",
    HUB_CLIENT_REL / "Sources" / "Generated" / "Types.swift",
    HUB_CLIENT_REL / "AuthSources" / "Generated" / "HubAuthClient.swift",
    HUB_CLIENT_REL / "AuthSources" / "Generated" / "Types.swift",
)

# How the shared package folder is filled (adhsdk docs/architecture/shared-external-packages.md).
EXTERNALPACKAGES_TOOL_REL = Path("Library/Developer/SharedPackages/.tools/externalpackages.py")
EXTERNALPACKAGES_REPO = "https://github.com/agenticdevelopmentstudio/externalpackages.git"


class XcgenError(Exception):
    """Something project.yml needs is missing; the message says what and how to fix it."""


class AdhsdkNotFound(XcgenError):
    """No candidate (the consumer's sibling adhsdk, this repo's submodule, or
    the --adhsdk-root path when one is given) holds every path project.yml
    references under ADHSDK_ROOT."""


def referenced_paths(project_yml: Path) -> dict[str, list[Path]]:
    """The ${ADHSDK_ROOT}/ and ${HOME}/ paths project.yml references, relative
    to that root, keyed by the variable name, in file order."""
    refs: dict[str, list[Path]] = {"ADHSDK_ROOT": [], "HOME": []}
    for line in project_yml.read_text(encoding="utf-8").splitlines():
        match = _REFERENCE_RE.match(line)
        if match:
            refs[match.group(1)].append(Path(match.group(2)))
    return refs


def _missing(root: Path, rels: list[Path]) -> list[Path]:
    return [root / rel for rel in rels if not (root / rel).exists()]


def resolve_adhsdk_root(repo_root: Path, required: list[Path],
                        adhsdk_root: Path | None = None) -> Path:
    """The absolute adhsdk checkout project.yml should reference: the first
    candidate holding every path in `required` (relative to adhsdk). An
    explicit `adhsdk_root` (relative to the current directory) is the only
    candidate."""
    repo_root = repo_root.resolve()
    candidates = []
    if adhsdk_root is not None:
        candidates.append(adhsdk_root.resolve())
    else:
        if repo_root.parent.name == "external":
            candidates.append(repo_root.parent / "adhsdk")
        candidates.append(repo_root / "external" / "adhsdk")
    reasons = []
    for candidate in candidates:
        missing = _missing(candidate, required)
        if not missing:
            return candidate
        reasons.append("%s lacks %s" % (candidate, ", ".join(str(m.relative_to(candidate)) for m in missing)))
    if adhsdk_root is not None:
        raise AdhsdkNotFound(
            "the --adhsdk-root checkout does not hold everything project.yml "
            "references: %s; check out or update the adhsdk at %s"
            % ("; ".join(reasons), candidates[0])
        )
    raise AdhsdkNotFound(
        "no adhsdk checkout holds everything project.yml references: %s; "
        "run `git submodule update --init external/adhsdk`" % "; ".join(reasons)
    )


def adhsdk_root_for_project(repo_root: Path, project_dir: Path, required: list[Path],
                            adhsdk_root: Path | None = None) -> str:
    """resolve_adhsdk_root, relative to project_dir (the value of ADHSDK_ROOT)."""
    return os.path.relpath(resolve_adhsdk_root(repo_root, required, adhsdk_root),
                           project_dir.resolve())


def check_shared_packages(home: Path, required: list[Path]) -> None:
    """Every ${HOME}/ package path project.yml references exists, or XcgenError
    naming the missing ones and how to install them."""
    missing = _missing(home, required)
    if not missing:
        return
    tool = home / EXTERNALPACKAGES_TOOL_REL
    if tool.is_file():
        how = "python3 %s install" % tool
    else:
        how = ("git clone %s, then run its setup/install"
               % EXTERNALPACKAGES_REPO)
    raise XcgenError(
        "missing shared Swift packages: %s; install them with `%s` "
        "(a package not in its packages.json is added there with "
        "`externalpackages.py pin`, never pinned here)"
        % (", ".join(str(m) for m in missing), how)
    )


def needs_hub_client(adhsdk_refs: list[Path]) -> bool:
    return any(HUB_CLIENT_REL in ref.parents for ref in adhsdk_refs)


def ensure_hub_client_sources(
    adhsdk_root: Path, run: Callable[..., subprocess.CompletedProcess] = subprocess.run
) -> None:
    """Make sure adhsdk's generated hub client sources exist, running adhsdk's
    generator when they do not; XcgenError when they still do not."""
    if not _missing(adhsdk_root, list(HUB_CLIENT_GENERATED_REL)):
        return
    generator = adhsdk_root / HUB_CLIENT_GENERATOR_REL
    command = "python3 %s" % generator
    if not generator.is_file():
        raise XcgenError(
            "the hub client's generated sources are missing under %s and its "
            "generator %s does not exist" % (adhsdk_root / HUB_CLIENT_REL, generator)
        )
    print("xcgen: generating the hub client: %s" % command, flush=True)
    completed = run([sys.executable, str(generator)], cwd=generator.parent.parent)
    still_missing = _missing(adhsdk_root, list(HUB_CLIENT_GENERATED_REL))
    if completed.returncode != 0 or still_missing:
        raise XcgenError(
            "generating the hub client failed (exit %d%s); fix it and run `%s`"
            % (completed.returncode,
               ", still missing " + ", ".join(str(m) for m in still_missing) if still_missing else "",
               command)
        )


def main(argv: list[str], home: Path | None = None,
         run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, default=DEFAULT_REPO)
    parser.add_argument("--adhsdk-root", type=Path, default=None)
    parser.add_argument("--version", action="store_true")
    args = parser.parse_args(argv)

    repo_root = args.repo.resolve()
    if args.version:
        try:
            version = (repo_root / "VERSION").read_text(encoding="utf-8").strip()
        except OSError as error:
            print("xcgen: cannot read %s: %s" % (repo_root / "VERSION", error), file=sys.stderr)
            return 2
        print("xcgen.py %s" % version)
        return 0
    project_dir = repo_root / PROJECT_DIR_REL
    home = home if home is not None else Path(os.environ.get("HOME", str(Path.home())))
    try:
        refs = referenced_paths(project_dir / PROJECT_YML)
    except OSError as error:
        print("xcgen: cannot read %s: %s" % (project_dir / PROJECT_YML, error), file=sys.stderr)
        return 2

    errors = []
    value = None
    try:
        value = adhsdk_root_for_project(repo_root, project_dir, refs["ADHSDK_ROOT"],
                                        args.adhsdk_root)
    except XcgenError as error:
        errors.append(error)
    try:
        check_shared_packages(home, refs["HOME"])
    except XcgenError as error:
        errors.append(error)
    if value is not None and not errors and needs_hub_client(refs["ADHSDK_ROOT"]):
        try:
            ensure_hub_client_sources((project_dir / value).resolve(), run)
        except XcgenError as error:
            errors.append(error)
    if errors:
        for error in errors:
            print("xcgen: %s" % error, file=sys.stderr)
        return 2

    print("ADHSDK_ROOT=%s" % value, flush=True)
    env = dict(os.environ, ADHSDK_ROOT=value)
    try:
        completed = run(
            ["xcodegen", "generate", "--spec", PROJECT_YML], cwd=project_dir, env=env
        )
    except FileNotFoundError:
        print("xcgen: xcodegen is not installed (brew install xcodegen)", file=sys.stderr)
        return 2
    return completed.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
