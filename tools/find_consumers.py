#!/usr/bin/env python3
"""Find every repo that uses the names moving out of adhsdk.

Walks --root (default ~/Development/projects) for git repos and records, per
repo, each old name (still pointing at adhsdk) and each new name (pointing at
adhintegrations / adhfeatures) it uses, with rel/path:line locations. The
old->new mapping and the skip rules live in tools/consumer_names.json.

- A repo that uses both an old and a new name is "mixed"; any mixed repo makes
  the scan exit 1. A consumer moves all of its uses in one branch.
- adhsdk, adhintegrations and adhfeatures define the names, so they are never
  reported as consumers.
- A consumer whose external/adhsdk checkout lacks the adhsdk commit that
  adhintegrations (or adhfeatures) is pinned to gets a drift warning.

Output: JSON on stdout; warnings also on stderr. Read-only: only read-only git
commands run against scanned repos.

Usage: python3 tools/find_consumers.py [--root PATH] [--names PATH] [--adhfeatures PATH]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
DEFAULT_NAMES = TOOLS_DIR / "consumer_names.json"
DEFAULT_ROOT = Path("~/Development/projects").expanduser()
DEFAULT_ADHFEATURES = Path("~/Development/projects/shared/adhfeatures").expanduser()

SWIFT_EXTS = {".swift"}
WEB_EXTS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".css"}
PROJECT_YML = "project.yml"
PACKAGE_JSON = "package.json"
MAX_FILE_BYTES = 2 * 1024 * 1024  # larger files are generated bundles, not sources
ADHSDK_REL = ("external", "adhsdk")


# ---------------------------------------------------------------- matchers


NEVER_MATCHES = re.compile(r"(?!)")


def _compile(alternation: str, build) -> re.Pattern:
    """build(alternation) as a regex; an empty name list matches nothing."""
    return re.compile(build(alternation)) if alternation else NEVER_MATCHES


class Matchers:
    """Compiled patterns for one names mapping."""

    def __init__(self, names: dict) -> None:
        old_swift = sorted(names["swift"], key=len, reverse=True)
        old_web = sorted(names["web"], key=len, reverse=True)
        new_swift = names["newPrefixes"]["swift"]
        new_web = names["newPrefixes"]["web"]

        swift_alt = "|".join(re.escape(n) for n in old_swift)
        new_swift_alt = "|".join(re.escape(p) + r"\w*" for p in new_swift)
        import_head = (
            r"^\s*(?:@\w+(?:\([^)]*\))?\s+)*"
            r"(?:(?:public|package|internal|fileprivate|private|open)\s+)?"
            r"import\s+(?:(?:typealias|struct|class|enum|protocol|let|var|func)\s+)?"
        )
        self.swift_import_old = _compile(swift_alt, lambda alt: import_head + rf"({alt})\b")
        self.swift_import_new = _compile(new_swift_alt, lambda alt: import_head + rf"({alt})\b")
        self.yml_old = _compile(swift_alt, lambda alt: rf"\b({alt})\b")
        self.yml_new = _compile(new_swift_alt, lambda alt: rf"\b({alt})\b")

        web_alt = "|".join(re.escape(n) for n in old_web)
        # A quoted literal equal to the name, or starting with "<name>/".
        self.web_old = _compile(web_alt, lambda alt: rf"""(['"`])({alt})(?:/[^'"`\n]*)?\1""")
        new_web_alt = "|".join(re.escape(p) + r"[^'\"`/\s]+" for p in new_web)
        self.web_new = _compile(new_web_alt, lambda alt: rf"""(['"`])({alt})(?:/[^'"`\n]*)?\1""")

    def scan_text(self, kind: str, text: str):
        """Yield (side, lang, name, line_no) for every use in one file."""
        for line_no, line in enumerate(text.splitlines(), start=1):
            if kind == "swift":
                pairs = (("old", self.swift_import_old), ("new", self.swift_import_new))
                lang = "swift"
            elif kind == "yml":
                pairs = (("old", self.yml_old), ("new", self.yml_new))
                lang = "swift"
            else:
                pairs = (("old", self.web_old), ("new", self.web_new))
                lang = "web"
            for side, pattern in pairs:
                for match in pattern.finditer(line):
                    name = match.group(2) if lang == "web" else match.group(1)
                    yield side, lang, name, line_no


def file_kind(name: str) -> str | None:
    if name == PROJECT_YML:
        return "yml"
    if name == PACKAGE_JSON:
        return "web"
    ext = os.path.splitext(name)[1]
    if ext in SWIFT_EXTS:
        return "swift"
    if ext in WEB_EXTS:
        return "web"
    return None


# ---------------------------------------------------------------- git


def git(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], capture_output=True, text=True, check=False
    )


def repo_name(repo: Path) -> str:
    """origin URL basename minus .git; without a remote, the directory name."""
    result = git(["config", "--get", "remote.origin.url"], repo)
    url = result.stdout.strip() if result.returncode == 0 else ""
    if url:
        base = re.split(r"[/:]", url.rstrip("/"))[-1]
        return base[:-4] if base.endswith(".git") else base
    return repo.name


def read_pins(integrations_root: Path, adhfeatures: Path) -> tuple[list[tuple[str, str]], list[str]]:
    """The adhsdk commits adhintegrations and (if it has one) adhfeatures pin."""
    pins: list[tuple[str, str]] = []
    warnings: list[str] = []
    sources = [("adhintegrations", integrations_root, True)]
    sources.append(("adhfeatures", adhfeatures, (adhfeatures / Path(*ADHSDK_REL)).exists()))
    for label, root, wanted in sources:
        if not wanted:
            continue
        result = git(["rev-parse", "HEAD:" + "/".join(ADHSDK_REL)], root)
        sha = result.stdout.strip()
        if result.returncode != 0 or not sha:
            warnings.append(f"cannot read the {label} adhsdk pin at {root}: {result.stderr.strip()}")
            continue
        pins.append((label, sha))
    return pins, warnings


def drift_warnings(repo_label: str, adhsdk_dirs: list[Path], pins: list[tuple[str, str]]) -> list[str]:
    warnings: list[str] = []
    for directory in adhsdk_dirs:
        if not (directory / ".git").exists():
            warnings.append(f"{repo_label}: adhsdk at {directory} is not checked out; cannot check the pins")
            continue
        for label, sha in pins:
            result = git(["merge-base", "--is-ancestor", sha, "HEAD"], directory)
            if result.returncode == 0:
                continue
            if result.returncode == 1:
                warnings.append(f"{repo_label}: adhsdk at {directory} lacks {sha} ({label} pin); bump it")
            else:
                detail = result.stderr.strip() or f"git exit {result.returncode}"
                warnings.append(
                    f"{repo_label}: adhsdk at {directory} does not know {sha} ({label} pin); "
                    f"fetch or bump it ({detail})"
                )
    return warnings


# ---------------------------------------------------------------- walk


class Repo:
    def __init__(self, path: Path, provider: bool) -> None:
        self.path = path
        self.provider = provider
        self.uses = {side: {"swift": {}, "web": {}} for side in ("old", "new")}
        self.adhsdk_dirs: list[Path] = []

    def add(self, side: str, lang: str, name: str, where: str) -> None:
        self.uses[side][lang].setdefault(name, []).append(where)

    def used(self, side: str) -> bool:
        return any(self.uses[side][lang] for lang in ("swift", "web"))


def is_skipped_dir(path: Path, name: str, names: dict) -> bool:
    if name in names["skipDirs"]:
        return True
    if any(name.endswith(suffix) for suffix in names["skipDirSuffixes"]):
        return True
    posix = path.as_posix()
    return any(posix.endswith("/" + skip.strip("/")) for skip in names["skipPaths"])


def walk(root: Path, names: dict, matchers: Matchers) -> list[Repo]:
    """Depth-first walk; skipped directories are pruned before descending."""
    providers = set(names["providerRepos"])
    repos: list[Repo] = []
    stack: list[tuple[Path, Repo | None]] = [(root, None)]
    while stack:
        directory, owner = stack.pop()
        try:
            entries = list(os.scandir(directory))
        except OSError:
            continue
        if any(e.name == ".git" for e in entries):
            owner = Repo(directory, repo_name(directory) in providers)
            repos.append(owner)
        for entry in entries:
            try:
                is_dir = entry.is_dir(follow_symlinks=False)
                is_file = entry.is_file(follow_symlinks=False)
            except OSError:
                continue
            path = Path(entry.path)
            if is_dir:
                if is_skipped_dir(path, entry.name, names):
                    if entry.name == ADHSDK_REL[0] and owner is not None and (path / ADHSDK_REL[1]).is_dir():
                        owner.adhsdk_dirs.append(path / ADHSDK_REL[1])
                    continue
                stack.append((path, owner))
            elif is_file and owner is not None and not owner.provider:
                kind = file_kind(entry.name)
                if kind is None:
                    continue
                try:
                    if entry.stat(follow_symlinks=False).st_size > MAX_FILE_BYTES:
                        continue
                    text = path.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                rel = path.relative_to(owner.path).as_posix()
                for side, lang, name, line_no in matchers.scan_text(kind, text):
                    owner.add(side, lang, name, f"{rel}:{line_no}")
    return repos


# ---------------------------------------------------------------- report


def repo_label(root: Path, repo: Path) -> str:
    try:
        rel = repo.relative_to(root).as_posix()
    except ValueError:
        return str(repo)
    return rel if rel != "." else repo.name


def sorted_uses(uses: dict) -> dict:
    return {
        lang: {name: sorted(set(locs), key=_loc_key) for name, locs in sorted(uses[lang].items())}
        for lang in ("swift", "web")
    }


def _loc_key(loc: str):
    path, _, line = loc.rpartition(":")
    return (path, int(line) if line.isdigit() else 0)


def scan(root: Path, names: dict, pins: list[tuple[str, str]], pin_warnings: list[str] | None = None) -> dict:
    matchers = Matchers(names)
    consumers = []
    all_warnings = list(pin_warnings or [])
    for repo in sorted(walk(root, names, matchers), key=lambda r: str(r.path)):
        if repo.provider or not (repo.used("old") or repo.used("new")):
            continue
        label = repo_label(root, repo.path)
        warnings = drift_warnings(label, sorted(repo.adhsdk_dirs), pins)
        all_warnings.extend(warnings)
        consumers.append(
            {
                "repo": label,
                "old": sorted_uses(repo.uses["old"]),
                "new": sorted_uses(repo.uses["new"]),
                "mixed": repo.used("old") and repo.used("new"),
                "warnings": warnings,
            }
        )
    return {
        "root": str(root),
        "consumers": consumers,
        "mixed": [c["repo"] for c in consumers if c["mixed"]],
        "warnings": all_warnings,
    }


def main(argv: list[str] | None = None, integrations_root: Path = REPO_ROOT) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="directory to scan")
    parser.add_argument("--names", type=Path, default=DEFAULT_NAMES, help="old->new mapping JSON")
    parser.add_argument("--adhfeatures", type=Path, default=DEFAULT_ADHFEATURES, help="adhfeatures checkout")
    args = parser.parse_args(argv)

    names = json.loads(args.names.read_text(encoding="utf-8"))
    pins, pin_warnings = read_pins(integrations_root, args.adhfeatures.expanduser())
    report = scan(args.root.expanduser().resolve(), names, pins, pin_warnings)
    json.dump(report, sys.stdout, indent=2)
    sys.stdout.write("\n")
    for warning in report["warnings"]:
        print(f"warning: {warning}", file=sys.stderr)
    for repo in report["mixed"]:
        print(f"mixed: {repo} uses both old and new names", file=sys.stderr)
    return 1 if report["mixed"] else 0


if __name__ == "__main__":
    sys.exit(main())
