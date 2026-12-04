#!/usr/bin/env python3
"""List what adhsdk still holds of the code that moved out in the adh-split.

Runs `git grep -E` over an adhsdk checkout for the moved Apple target names
(and their `Tests` targets), the moved @adh-sdk web package names and
@adh-sdk/data's integrations module. History is skipped, because it records
what was true when written: recipe version copies (cookbook/**/versions/),
recipe history parts (cookbook/**/history.md), change-history table rows
(`| 1.2.3 | ...`), the top-level docs/ folder and every CHANGELOG.md.

The boundary after a name is spelled out (`[^A-Za-z0-9_-]` or end of line)
rather than `\\b`, which POSIX ERE, and so Apple's git grep -E, does not have.

Prints one `path:line:text` line per hit. Exits 0 when nothing is left, 1 on any
hit, 2 when the path is not a git checkout or git grep fails.

Usage: python3 tools/phase8_leftovers.py --adhsdk PATH
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys

END = r"([^A-Za-z0-9_-]|$)"
PATTERN = (
    r"AgenticDeveloperHubSDK(Integrations|Mail|HubMail|HubMailBridge)(Tests)?" + END
    + r"|@adh-sdk/(integrations|hub-mail|adh-billing|adh-products|adh-site-homes|shipr)" + END
    + r"|data/src/integrations"
    + r"|@adh-sdk/data/integrations"
)
EXCLUDES = [
    ":(exclude,glob)cookbook/**/versions/**",
    ":(exclude,glob)cookbook/**/history.md",
    ":(exclude,glob)docs/**",
    ":(exclude,glob)**/CHANGELOG.md",
]
HISTORY_ROW = re.compile(r"^\s*\|\s*\d+\.\d+\.\d+\s*\|")


def is_history_row(hit: str) -> bool:
    """True for a `path:line:text` hit whose text is a change-history table row."""
    parts = hit.split(":", 2)
    return len(parts) == 3 and bool(HISTORY_ROW.match(parts[2]))


def leftovers(adhsdk: str) -> list[str]:
    """Return the hit lines; raise RuntimeError when git grep itself fails."""
    result = subprocess.run(
        ["git", "-C", adhsdk, "grep", "-n", "-E", PATTERN, "--", ".", *EXCLUDES],
        capture_output=True,
        text=True,
    )
    if result.returncode == 1:  # git grep: no match
        return []
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git grep exited {result.returncode}")
    return [line for line in result.stdout.splitlines() if line and not is_history_row(line)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--adhsdk", required=True, help="path to an adhsdk checkout")
    args = parser.parse_args(argv)
    try:
        hits = leftovers(args.adhsdk)
    except RuntimeError as err:
        print(f"phase8_leftovers: {err}", file=sys.stderr)
        return 2
    for hit in hits:
        print(hit)
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
