#!/usr/bin/env python3
"""List what adhsdk still holds of the code that moved out in the adh-split.

Runs `git grep` over an adhsdk checkout for the moved Apple target names, the
moved @adh-sdk web package names and @adh-sdk/data's integrations module.
Recipe history (cookbook/**/versions/), docs/ and CHANGELOG.md files are
skipped: they record what was true when written.

Prints one `path:line:text` line per hit. Exits 0 when nothing is left, 1 on any
hit, 2 when the path is not a git checkout or git grep fails.

Usage: python3 tools/phase8_leftovers.py --adhsdk PATH
"""
from __future__ import annotations

import argparse
import subprocess
import sys

PATTERN = (
    r"AgenticDeveloperHubSDK(Integrations|Mail|HubMail|HubMailBridge)\b"
    r"|@adh-sdk/(integrations|hub-mail|adh-billing|adh-products|adh-site-homes|shipr)\b"
    r"|data/src/integrations"
    r"|@adh-sdk/data/integrations"
)
EXCLUDES = [":!cookbook/**/versions/**", ":!docs/**", ":!**/CHANGELOG.md"]


def leftovers(adhsdk: str) -> list[str]:
    """Return the hit lines; raise RuntimeError when git grep itself fails."""
    result = subprocess.run(
        ["git", "-C", adhsdk, "grep", "-n", "-E", PATTERN, "--", *EXCLUDES],
        capture_output=True,
        text=True,
    )
    if result.returncode == 1:  # git grep: no match
        return []
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git grep exited {result.returncode}")
    return [line for line in result.stdout.splitlines() if line]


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
