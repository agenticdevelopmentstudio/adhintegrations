#!/usr/bin/env python3
"""The cookbook project file: this repo keeps its project in a format 3
`cookbook/cookbook.json`, with no `.cookr.json` beside it.

Reads the checkout only. The one live check (`cookbook-project config show`)
runs under a temporary HOME and ADTOOLKIT_HOME, and is skipped where the
command is not installed.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT_FILE = ROOT / "cookbook" / "cookbook.json"
RDID = "adhintegrations"
PROJECT_ID = "e5c0d856-2aa0-45f3-b171-c548098fbdfb"
# The dependencies the old `.cookr.json` declared: name -> id.
DEPENDENCIES = {
    "adhsdk": "eb43aec5-c57d-48c2-acc5-f3ebae99aec1"
}
# Docs that described `.cookr.json` and `cookr` commands before the migration.
MIGRATED_DOCS = ("AGENTS.md",)

VERSION = re.compile(r"\d+\.\d+\.\d+")
RANGE = re.compile(r"\*|\d+\.\*|\d+\.\d+\.\*|\d+\.\d+\.\d+")
GIT_URL = re.compile(r"(https://|ssh://|git://)[^\s]+|[^\s/@]+@[^\s/:]+:[^\s]+")
OLD_NAMES = re.compile(r"(?<![\w.])(\.cookr\.json|cookr)(?!\w)")


def project() -> dict:
    return json.loads(PROJECT_FILE.read_text(encoding="utf-8"))


class TheProjectFile(unittest.TestCase):
    def test_there_is_no_cookr_json_at_the_root(self):
        self.assertFalse((ROOT / ".cookr.json").exists())

    def test_the_project_file_is_format_3(self):
        self.assertIs(type(project()["format"]), int)
        self.assertEqual(project()["format"], 3)

    def test_the_version_is_major_minor_revision(self):
        version = project().get("version")
        self.assertIsInstance(version, str)
        self.assertRegex(version, VERSION)
        self.assertTrue(VERSION.fullmatch(version))

    def test_the_identity_survived_the_upgrade(self):
        self.assertEqual(project()["id"], PROJECT_ID)
        self.assertEqual(project()["rdid"], RDID)

    def test_the_settings_are_under_the_new_keys_only(self):
        data = project()
        for key in ("dirs", "skip", "dependencies"):
            self.assertIsInstance(data.get(key), list, key)
        if "designs" in data:  # written only by a project with design standards
            self.assertIsInstance(data["designs"], dict)
        for old in ("roots", "ignore", "standards", "cookbook"):
            self.assertNotIn(old, data)

    def test_every_dir_names_its_path_platform_kind_and_group(self):
        dirs = project()["dirs"]
        self.assertTrue(dirs)
        for entry in dirs:
            self.assertEqual(sorted(entry), ["group", "kind", "path", "platform"], entry)
            self.assertTrue((ROOT / entry["path"]).is_dir(), entry["path"])
        paths = [d["path"] for d in dirs]
        self.assertEqual(len(paths), len(set(paths)))

    def test_every_skip_entry_is_a_pattern(self):
        for pattern in project()["skip"]:
            self.assertIsInstance(pattern, str)
            self.assertTrue(pattern)


class TheDependencies(unittest.TestCase):
    def test_the_declared_dependencies_are_the_ones_cookr_json_held(self):
        found = {d["name"]: d["id"] for d in project()["dependencies"]}
        self.assertEqual(found, DEPENDENCIES)

    def test_no_dependency_is_listed_twice(self):
        deps = project()["dependencies"]
        self.assertEqual(len(deps), len({d["id"] for d in deps}))
        self.assertEqual(len(deps), len({d["name"] for d in deps}))

    def test_every_dependency_has_id_name_source_and_range_and_no_location(self):
        for dep in project()["dependencies"]:
            self.assertEqual(sorted(dep), ["id", "name", "range", "source"], dep)

    def test_every_source_is_a_git_url(self):
        for dep in project()["dependencies"]:
            self.assertTrue(GIT_URL.fullmatch(dep["source"]), dep["source"])
            self.assertFalse(Path(dep["source"]).exists(), dep["source"])

    def test_every_range_is_a_version_range(self):
        for dep in project()["dependencies"]:
            self.assertTrue(RANGE.fullmatch(dep["range"]), dep["range"])


class TheDocs(unittest.TestCase):
    def test_the_migrated_docs_name_no_old_file_or_command(self):
        for rel in MIGRATED_DOCS:
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIsNone(OLD_NAMES.search(text), rel)

    def test_the_migrated_docs_name_the_project_file_and_its_command(self):
        for rel in MIGRATED_DOCS:
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("cookbook/cookbook.json", text, rel)
            self.assertIn("cookbook-project", text, rel)


@unittest.skipUnless(shutil.which("cookbook-project"), "cookbook-project is not installed")
class TheProjectLoads(unittest.TestCase):
    def test_config_show_exits_0_with_an_empty_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = {**os.environ, "HOME": tmp, "ADTOOLKIT_HOME": str(Path(tmp) / "adtoolkit")}
            run = subprocess.run(["cookbook-project", "config", "show", "-p", str(ROOT)],
                                 capture_output=True, text=True, env=env)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("format: 3", run.stdout)


if __name__ == "__main__":
    unittest.main()
