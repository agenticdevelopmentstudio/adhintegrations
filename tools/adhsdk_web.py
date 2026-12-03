#!/usr/bin/env python3
"""Install and build adhsdk's web workspace inside the external/adhsdk submodule.

The web packages here `link:` the built `@adh-sdk/*` packages, so their `dist/`
must exist. This runs, in external/adhsdk/packages/web:

    pnpm install --frozen-lockfile
    pnpm --filter '<pkg>...' ... run build      (one filter per ADHSDK_PACKAGES entry)

Both write only adhsdk's git-ignored node_modules/ and dist/. No tracked file
changes. The subprocesses' output goes to stderr so stdout stays one JSON object.

Usage:
    python3 tools/adhsdk_web.py [--root PATH] [--version]

--root  the adhintegrations checkout; defaults to the one holding this script.

Prints {"steps": [{"cmd": [...], "exit": n}], "ok": bool}, stopping at the first
failing step. Exit 0 only when every step succeeded. A step that cannot start
(pnpm not on PATH, a stderr with no file descriptor) is recorded with
"exit": null and an "error", the report gains a top-level "error", and the exit
is 1. Exit 2, with {"error": "..."}, when the submodule is not checked out.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Callable

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
WEB_REL = Path("external/adhsdk/packages/web")

# The adhsdk packages the integration packages import. `<name>...` builds the
# package and everything it depends on.
ADHSDK_PACKAGES = (
    "@adh-sdk/auth",
    "@adh-sdk/crud",
    "@adh-sdk/data",
    "@adh-sdk/resource",
    "@adh-sdk/ui",
)


def version(root: Path) -> str:
    return (root / "VERSION").read_text().strip()


def commands() -> list[list[str]]:
    build = ["pnpm"]
    for name in ADHSDK_PACKAGES:
        build += ["--filter", name + "..."]
    build += ["run", "build"]
    return [["pnpm", "install", "--frozen-lockfile"], build]


def main(argv: list[str],
         run: Callable[..., subprocess.CompletedProcess] = subprocess.run) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--version", action="store_true")
    args = parser.parse_args(argv)
    root = args.root.resolve()

    if args.version:
        print("adhsdk_web.py %s" % version(root))
        return 0

    web = root / WEB_REL
    if not (web / "package.json").is_file():
        print(json.dumps({"error": "%s is missing: run git submodule update --init external/adhsdk"
                          % (web / "package.json")}))
        return 2

    steps = []
    report = {"steps": steps, "ok": True}
    for cmd in commands():
        try:
            result = run(cmd, cwd=web, stdout=sys.stderr)
        except OSError as exc:
            # pnpm not on PATH (FileNotFoundError), or a sys.stderr with no file
            # descriptor (io.UnsupportedOperation): a failed step, not a traceback,
            # so stdout still carries the JSON report.
            steps.append({"cmd": cmd, "exit": None, "error": str(exc)})
            report.update(ok=False, error="%s: %s" % (cmd[0], exc))
            break
        steps.append({"cmd": cmd, "exit": result.returncode})
        if result.returncode != 0:
            report["ok"] = False
            break
    print(json.dumps(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
