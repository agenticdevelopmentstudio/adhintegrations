#!/usr/bin/env python3
"""Tests for find_consumers.py — above all, that a mixed repo CAN fail.

Fake repos are made with `git init` under pytest's tmp_path. Covered: old and
new names found with rel/path:line; word boundaries (HubMailBridge is not
HubMail, @adh-sdk/integrations-foo is not @adh-sdk/integrations); mixed repos
exit 1; skipped dirs and provider repos are never reported; adhsdk drift warns.

pytest-style functions with plain asserts.
Run: pytest tools/find_consumers_test.py   or   python3 tools/find_consumers_test.py"""
from __future__ import annotations

import importlib.util
import inspect
import json
import subprocess
import sys
import tempfile
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "find_consumers_under_test", Path(__file__).resolve().parent / "find_consumers.py"
)
fc = importlib.util.module_from_spec(_SPEC)
sys.modules["find_consumers_under_test"] = fc
_SPEC.loader.exec_module(fc)

NAMES = json.loads((Path(__file__).resolve().parent / "consumer_names.json").read_text(encoding="utf-8"))

GIT_ID = ["-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false"]


def run_git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *GIT_ID, "-C", str(cwd), *args], capture_output=True, text=True, check=True
    )
    return result.stdout.strip()


def make_repo(path: Path, origin: str | None = None) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    run_git(path, "init", "-q")
    if origin:
        run_git(path, "remote", "add", "origin", origin)
    return path


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def scan(root: Path, pins=()) -> dict:
    return fc.scan(root, NAMES, list(pins))


def consumer(report: dict, repo: str) -> dict:
    found = [c for c in report["consumers"] if c["repo"] == repo]
    assert found, f"{repo} not reported; consumers: {[c['repo'] for c in report['consumers']]}"
    return found[0]


def repos(report: dict) -> list[str]:
    return [c["repo"] for c in report["consumers"]]


def test_old_swift_import_found_with_path_and_line(tmp_path):
    app = make_repo(tmp_path / "app")
    write(app / "Sources/App/Mail.swift", "import Foundation\n@testable import AgenticDeveloperHubSDKMail\n")
    entry = consumer(scan(tmp_path), "app")
    assert entry["old"]["swift"] == {"AgenticDeveloperHubSDKMail": ["Sources/App/Mail.swift:2"]}
    assert entry["mixed"] is False


def test_project_yml_target_name_found(tmp_path):
    app = make_repo(tmp_path / "app")
    write(
        app / "project.yml",
        "targets:\n  App:\n    dependencies:\n      - target: AgenticDeveloperHubSDKIntegrations\n",
    )
    entry = consumer(scan(tmp_path), "app")
    assert entry["old"]["swift"] == {"AgenticDeveloperHubSDKIntegrations": ["project.yml:4"]}


def test_hub_mail_bridge_does_not_count_as_hub_mail(tmp_path):
    app = make_repo(tmp_path / "app")
    write(app / "A.swift", "import AgenticDeveloperHubSDKHubMailBridge\n")
    write(app / "project.yml", "      - target: AgenticDeveloperHubSDKHubMailBridge\n")
    entry = consumer(scan(tmp_path), "app")
    assert set(entry["old"]["swift"]) == {"AgenticDeveloperHubSDKHubMailBridge"}
    assert "AgenticDeveloperHubSDKHubMail" not in entry["old"]["swift"]


def test_swift_name_must_be_an_import(tmp_path):
    app = make_repo(tmp_path / "app")
    write(app / "A.swift", "// see AgenticDeveloperHubSDKMail for details\nlet x = 1\n")
    assert repos(scan(tmp_path)) == []


def test_swift_import_attributes_access_levels_and_kinds(tmp_path):
    app = make_repo(tmp_path / "app")
    lines = [
        "@preconcurrency import AgenticDeveloperHubSDKMail",
        "public import AgenticDeveloperHubSDKMail",
        "@_exported import AgenticDeveloperHubSDKMail",
        "import struct AgenticDeveloperHubSDKMail.Message",
        "@_implementationOnly import AgenticDeveloperHubSDKMail",
        "@testable @preconcurrency package import AgenticDeveloperHubSDKMail",
        "internal import AgenticDeveloperHubSDKMail",
        "fileprivate import AgenticDeveloperHubSDKMail",
        "private import AgenticDeveloperHubSDKMail",
        "@available(macOS 13, *) import AgenticDeveloperHubSDKMail",
    ]
    write(app / "A.swift", "\n".join(lines) + "\n")
    entry = consumer(scan(tmp_path), "app")
    assert entry["old"]["swift"] == {"AgenticDeveloperHubSDKMail": [f"A.swift:{i}" for i in range(1, len(lines) + 1)]}


def test_empty_name_lists_match_nothing():
    empty = dict(NAMES, swift={}, web={}, newPrefixes={"swift": [], "web": []})
    matchers = fc.Matchers(empty)
    swift = list(matchers.scan_text("swift", "import Foundation\nimport ADHIntegrationsMail\n"))
    yml = list(matchers.scan_text("yml", "      - target: Foundation\n"))
    web = list(matchers.scan_text("web", "import x from 'react';\nconst y = \"\";\n"))
    assert swift == [] and yml == [] and web == [], (swift, yml, web)


def test_empty_swift_mapping_keeps_web_scan(tmp_path):
    empty = dict(NAMES, swift={})
    matchers = fc.Matchers(empty)
    assert list(matchers.scan_text("swift", "import Foundation\n")) == []
    found = list(matchers.scan_text("web", "import { Pane } from '@adh-sdk/integrations/pane';\n"))
    assert [name for _, _, name, _ in found] == ["@adh-sdk/integrations"]


def test_web_import_and_package_json_key_found(tmp_path):
    site = make_repo(tmp_path / "site")
    write(site / "src/page.tsx", "import { Pane } from '@adh-sdk/integrations/pane';\n")
    write(site / "package.json", '{\n  "dependencies": {\n    "@adh-sdk/hub-mail": "workspace:*"\n  }\n}\n')
    entry = consumer(scan(tmp_path), "site")
    assert entry["old"]["web"] == {
        "@adh-sdk/hub-mail": ["package.json:3"],
        "@adh-sdk/integrations": ["src/page.tsx:1"],
    }


def test_longer_web_package_not_matched(tmp_path):
    site = make_repo(tmp_path / "site")
    write(site / "src/a.ts", 'import x from "@adh-sdk/integrations-foo";\nconst y = "@adh-sdk/shiprx";\n')
    assert repos(scan(tmp_path)) == []


def test_new_names_recorded(tmp_path):
    app = make_repo(tmp_path / "app")
    write(app / "A.swift", "import ADHIntegrationsMail\n")
    write(app / "web/b.ts", "import { x } from '@adh-features/billing/server';\n")
    entry = consumer(scan(tmp_path), "app")
    assert entry["new"]["swift"] == {"ADHIntegrationsMail": ["A.swift:1"]}
    assert entry["new"]["web"] == {"@adh-features/billing": ["web/b.ts:1"]}
    assert entry["mixed"] is False


def test_mixed_repo_is_reported_and_exits_1(tmp_path):
    app = make_repo(tmp_path / "app")
    write(app / "A.swift", "import AgenticDeveloperHubSDKMail\n")
    write(app / "web/b.ts", "import x from '@adh-integrations/pane';\n")
    clean = make_repo(tmp_path / "clean")
    write(clean / "B.swift", "import ADHIntegrationsMail\n")
    report = scan(tmp_path)
    assert consumer(report, "app")["mixed"] is True
    assert consumer(report, "clean")["mixed"] is False
    assert report["mixed"] == ["app"]
    code = fc.main(["--root", str(tmp_path), "--adhfeatures", str(tmp_path / "no-adhfeatures")])
    assert code == 1


def test_clean_scan_exits_0(tmp_path):
    app = make_repo(tmp_path / "app")
    write(app / "A.swift", "import AgenticDeveloperHubSDKMail\n")
    code = fc.main(["--root", str(tmp_path), "--adhfeatures", str(tmp_path / "no-adhfeatures")])
    assert code == 0


def test_skipped_dirs_not_scanned(tmp_path):
    app = make_repo(tmp_path / "app")
    old = "import AgenticDeveloperHubSDKMail\n"
    write(app / "node_modules/pkg/A.swift", old)
    write(app / "external/adhsdk/A.swift", old)
    write(app / ".claude/worktrees/feature/A.swift", old)
    write(app / "x-deployment/A.swift", old)
    deployed = make_repo(tmp_path / "app-deployment")
    write(deployed / "A.swift", old)
    worktree = make_repo(tmp_path / "other/.claude/worktrees/wt")
    write(worktree / "A.swift", old)
    assert repos(scan(tmp_path)) == []


def test_provider_repos_not_reported(tmp_path):
    old_and_new = "import AgenticDeveloperHubSDKMail\nimport ADHIntegrationsMail\n"
    sdk = make_repo(tmp_path / "sdk-checkout", origin="git@github.com:example/adhsdk.git")
    write(sdk / "A.swift", old_and_new)
    integrations = make_repo(tmp_path / "integ", origin="https://github.com/example/adhintegrations")
    write(integrations / "A.swift", old_and_new)
    features = make_repo(tmp_path / "adhfeatures")  # no remote: directory name decides
    write(features / "a.ts", "import x from '@adh-sdk/shipr';\nimport y from '@adh-features/shipr';\n")
    report = scan(tmp_path)
    assert repos(report) == []
    assert report["mixed"] == []


def test_file_belongs_to_nearest_repo(tmp_path):
    outer = make_repo(tmp_path / "outer")
    inner = make_repo(outer / "inner")
    write(inner / "A.swift", "import AgenticDeveloperHubSDKMail\n")
    assert repos(scan(tmp_path)) == ["outer/inner"]


def commit(repo: Path, message: str) -> str:
    run_git(repo, "commit", "-q", "--allow-empty", "-m", message)
    return run_git(repo, "rev-parse", "HEAD")


def test_drift_warning_when_pin_not_an_ancestor(tmp_path):
    app = make_repo(tmp_path / "app")
    write(app / "A.swift", "import AgenticDeveloperHubSDKMail\n")
    sdk = make_repo(app / "websites/external/adhsdk")
    commit(sdk, "base")
    base_branch = run_git(sdk, "rev-parse", "--abbrev-ref", "HEAD")
    run_git(sdk, "checkout", "-q", "-b", "ahead")
    pin = commit(sdk, "newer")
    run_git(sdk, "checkout", "-q", base_branch)
    report = scan(tmp_path, pins=[("adhintegrations", pin)])
    expected = f"app: adhsdk at {sdk} lacks {pin} (adhintegrations pin); bump it"
    assert consumer(report, "app")["warnings"] == [expected]
    assert expected in report["warnings"]


def test_no_drift_warning_when_pin_is_an_ancestor(tmp_path):
    app = make_repo(tmp_path / "app")
    write(app / "A.swift", "import AgenticDeveloperHubSDKMail\n")
    sdk = make_repo(app / "external/adhsdk")
    pin = commit(sdk, "base")
    commit(sdk, "newer")
    report = scan(tmp_path, pins=[("adhintegrations", pin)])
    assert consumer(report, "app")["warnings"] == []


def test_unknown_pin_warns(tmp_path):
    app = make_repo(tmp_path / "app")
    write(app / "A.swift", "import AgenticDeveloperHubSDKMail\n")
    sdk = make_repo(app / "external/adhsdk")
    commit(sdk, "base")
    report = scan(tmp_path, pins=[("adhintegrations", "0" * 40)])
    warnings = consumer(report, "app")["warnings"]
    assert len(warnings) == 1 and "does not know" in warnings[0], warnings


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in sorted(globals().items()) if name.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            if "tmp_path" in inspect.signature(fn).parameters:
                with tempfile.TemporaryDirectory() as tmp:
                    fn(Path(tmp).resolve())
            else:
                fn()
        except AssertionError as error:
            failed += 1
            print(f"FAIL {name}: {error}")
    print(f"{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
