#!/usr/bin/env python3
"""Checks `.sharedbuilds.json`, the file that tells `sharedbuilds` how to build this repo.

`sharedbuilds` builds one commit of this repo's web workspace once and shares
the build with every project that pins the commit. It checks the file's shape
itself; what it cannot know is whether the file is still true of this repo.
These tests are that half: the workspace exists, the commands run scripts that
exist, every package the globs match builds the declared output, and `nested`
names exactly the family repos the workspace's packages `link:` under
`external/`, each a submodule of this repo at that path.

Run: python3 tools/sharedbuilds_declaration_test.py
"""
from __future__ import annotations

import copy
import glob
import json
import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / ".sharedbuilds.json"
WEB = "packages/web"
# What criterion 2.2 of the sharedbuilds contract asks this file to name.
PARTS = ("web workspace", "family repos")


def load() -> dict:
    return json.loads(FILE.read_text(encoding="utf-8"))


def missing_parts(declaration: dict) -> list[str]:
    """The parts of PARTS that `declaration` does not name, in PARTS' order."""
    web = declaration.get("web") or {}
    named = {"web workspace": bool(web.get("directory")), "family repos": bool(web.get("nested"))}
    return [part for part in PARTS if not named[part]]


def matched_folders(web: dict) -> set[str]:
    """The package folders the declared globs match, relative to the workspace:
    the tool's own rule (each glob is relative to `directory`, and a match
    counts when it is a folder holding a package.json)."""
    directory = ROOT / web["directory"]
    found = set()
    for pattern in web["packages"]:
        for match in glob.glob(os.path.join(glob.escape(str(directory)), pattern)):
            folder = Path(match)
            if folder.is_dir() and (folder / "package.json").is_file():
                found.add(folder.relative_to(directory).as_posix())
    return found


def submodules() -> dict[str, str]:
    """`{repo name: path}` of this repo's submodules: the name is the last part
    of the URL, without `.git`, which is the name the store files a repo under."""
    text = (ROOT / ".gitmodules").read_text(encoding="utf-8")
    found = {}
    for section in re.split(r"^\[submodule [^\]]*\]\s*$", text, flags=re.M)[1:]:
        path = re.search(r"^\s*path\s*=\s*(\S+)\s*$", section, flags=re.M)
        url = re.search(r"^\s*url\s*=\s*(\S+)\s*$", section, flags=re.M)
        if path and url:
            name = url.group(1).rstrip("/").rsplit("/", 1)[-1].removesuffix(".git")
            found[name] = path.group(1)
    return found


def linked_repos(web: dict) -> set[str]:
    """The `external/<repo>` folders the workspace's packages reach with a
    `link:` or `file:` dependency, relative to the repo root."""
    directory = ROOT / web["directory"]
    manifests = [directory / "package.json"]
    manifests += [directory / folder / "package.json" for folder in matched_folders(web)]
    found = set()
    for manifest in manifests:
        data = json.loads(manifest.read_text(encoding="utf-8"))
        for section in ("dependencies", "devDependencies", "peerDependencies",
                        "optionalDependencies"):
            for spec in (data.get(section) or {}).values():
                if not isinstance(spec, str) or not spec.startswith(("link:", "file:")):
                    continue
                target = os.path.normpath(manifest.parent / spec.split(":", 1)[1])
                parts = Path(os.path.relpath(target, ROOT)).parts
                if parts[0] == "..":
                    found.add(target)          # outside the repo: no nested path can name it
                elif parts[0] == "external":
                    found.add("/".join(parts[:2]))
    return found


class TheFile(unittest.TestCase):
    def test_is_at_the_repo_root_and_is_json(self):
        self.assertTrue(FILE.is_file(), f"{FILE} is missing")
        self.assertEqual(load()["version"], 1)

    @unittest.skipUnless((ROOT / ".git").exists() and shutil.which("git"), "not a git checkout")
    def test_is_tracked_by_git(self):
        # an untracked or ignored file is in no commit, and a build reads the commit
        result = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "--error-unmatch", FILE.name],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_names_the_workspace_and_the_family_repos(self):
        self.assertEqual(missing_parts(load()), [])

    def test_a_file_missing_either_part_is_caught(self):
        for part, key in (("web workspace", "directory"), ("family repos", "nested")):
            with self.subTest(part=part):
                broken = copy.deepcopy(load())
                del broken["web"][key]
                self.assertEqual(missing_parts(broken), [part])
        emptied = copy.deepcopy(load())
        emptied["web"]["nested"] = {}
        self.assertEqual(missing_parts(emptied), ["family repos"])

    def test_it_declares_a_web_build_only(self):
        # the Apple packages here are not built into the store
        self.assertNotIn("apple", load())


class Web(unittest.TestCase):
    def setUp(self):
        self.web = load()["web"]
        self.package = json.loads((ROOT / WEB / "package.json").read_text(encoding="utf-8"))

    def test_the_workspace_exists(self):
        self.assertEqual(self.web["directory"], WEB)
        self.assertTrue((ROOT / WEB / "pnpm-workspace.yaml").is_file())
        self.assertTrue((ROOT / WEB / "pnpm-lock.yaml").is_file())

    def test_the_install_command(self):
        self.assertEqual(self.web["install"], ["pnpm", "install", "--frozen-lockfile"])

    def test_the_build_command_runs_a_script_the_workspace_has(self):
        build = self.web["build"]
        self.assertEqual(build[:2], ["pnpm", "run"])
        self.assertIn(build[2], self.package["scripts"])

    def test_every_package_folder_is_matched_and_builds_the_output(self):
        self.assertEqual(self.web["output"], "dist")
        matched = matched_folders(self.web)
        on_disk = {folder.parent.relative_to(ROOT / WEB).as_posix()
                   for folder in (ROOT / WEB / "packages").glob("*/package.json")}
        self.assertTrue(on_disk)
        self.assertEqual(matched, on_disk)
        for folder in sorted(matched):
            with self.subTest(package=folder):
                data = json.loads((ROOT / WEB / folder / "package.json").read_text(encoding="utf-8"))
                self.assertTrue(data.get("name"))
                self.assertIn("build", data.get("scripts", {}))
                self.assertIn("dist/", json.dumps(data.get("exports", data.get("main", ""))))


class Nested(unittest.TestCase):
    def setUp(self):
        self.web = load()["web"]
        self.nested = self.web["nested"]

    def test_every_nested_repo_is_under_external(self):
        for name, path in self.nested.items():
            with self.subTest(repo=name):
                self.assertEqual(path, f"external/{name}")

    def test_every_nested_repo_is_a_submodule_of_that_name_at_that_path(self):
        declared = submodules()
        for name, path in self.nested.items():
            with self.subTest(repo=name):
                self.assertEqual(declared.get(name), path)

    def test_nested_names_the_linked_repos_and_no_others(self):
        self.assertEqual(set(self.nested.values()), linked_repos(self.web))

    def test_a_repo_left_out_or_added_is_caught(self):
        linked = linked_repos(self.web)
        fewer = dict(list(self.nested.items())[1:])
        self.assertNotEqual(set(fewer.values()), linked)
        more = {**self.nested, "adhother": "external/adhother"}
        self.assertNotEqual(set(more.values()), linked)


@unittest.skipUnless(shutil.which("sharedbuilds"), "sharedbuilds is not installed")
class TheTool(unittest.TestCase):
    def test_the_tool_reads_the_file_as_valid_and_prints_it_back(self):
        result = subprocess.run(["sharedbuilds", "declaration", "--repo", str(ROOT), "--json"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        answer = json.loads(result.stdout)
        self.assertTrue(answer["valid"])
        self.assertEqual(answer["kinds"], ["web"])
        self.assertEqual(answer["declaration"]["web"], load()["web"])


if __name__ == "__main__":
    unittest.main()
