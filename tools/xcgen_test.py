#!/usr/bin/env python3
"""Tests for xcgen.py — above all, that ADHSDK_ROOT never dangles.

Inside a consumer's external/, the sibling adhsdk wins only when it holds every
path project.yml references under ${ADHSDK_ROOT}; otherwise the repo's own
submodule does; with neither, the script exits 2 instead of generating a broken
reference. --adhsdk-root replaces those candidates with the one path it names,
relative to the current directory, under the same rule. Missing shared packages
and hub client sources also exit 2, and the hub client's generator runs when
its sources are missing.

pytest-style functions with plain asserts.
Run: pytest tools/xcgen_test.py   or   python3 tools/xcgen_test.py"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "xcgen_under_test", Path(__file__).resolve().parent / "xcgen.py"
)
xcgen = importlib.util.module_from_spec(_SPEC)
sys.modules["xcgen_under_test"] = xcgen
_SPEC.loader.exec_module(xcgen)

SDK_PROJECT = Path("packages/apple/AgenticDeveloperHubSDK/AgenticDeveloperHubSDK.xcodeproj")
CLIENT_PROJECT = xcgen.HUB_CLIENT_REL / "AgenticDeveloperHubClient.xcodeproj"
SHARED_RUNTIME = Path("packages/apple/AgenticDeveloperHubSDK/SharedRuntime")
ADHSDK_REFS = [SDK_PROJECT, CLIENT_PROJECT, SHARED_RUNTIME]
PACKAGE_REFS = [Path("Library/Developer/SharedPackages/GRDB.swift"),
                Path("Library/Developer/SharedPackages/AppAuth-iOS")]

PROJECT_YML = """name: Fixture
projectReferences:
  AgenticDeveloperHubSDK:
    path: ${ADHSDK_ROOT}/%s
  AgenticDeveloperHubClient:
    path: ${ADHSDK_ROOT}/%s
packages:
  GRDB:
    path: ${HOME}/%s
  AppAuth:
    path: ${HOME}/%s
  SharedRuntime:
    path: ${ADHSDK_ROOT}/%s
targets:
  Local:
    sources:
      - path: ../../../catalog/providers.json
""" % (SDK_PROJECT, CLIENT_PROJECT, PACKAGE_REFS[0], PACKAGE_REFS[1], SHARED_RUNTIME)


def make_adhsdk(root: Path, refs=ADHSDK_REFS, generated: bool = True) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    for rel in refs:
        (root / rel).mkdir(parents=True)
    if generated:
        for rel in xcgen.HUB_CLIENT_GENERATED_REL:
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text("// generated\n")
    return root


def make_repo(root: Path) -> Path:
    (root / xcgen.PROJECT_DIR_REL).mkdir(parents=True)
    (root / xcgen.PROJECT_DIR_REL / "project.yml").write_text(PROJECT_YML)
    return root


def make_home(root: Path, refs=PACKAGE_REFS) -> Path:
    for rel in refs:
        (root / rel).mkdir(parents=True)
    return root


def no_xcodegen(cmd, **kwargs):
    raise AssertionError("xcodegen must not run: %r" % (cmd,))


def test_referenced_paths_reads_project_yml():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp) / "adhintegrations")
        refs = xcgen.referenced_paths(repo / xcgen.PROJECT_DIR_REL / "project.yml")
        assert refs["ADHSDK_ROOT"] == ADHSDK_REFS
        assert refs["HOME"] == PACKAGE_REFS
        assert xcgen.needs_hub_client(refs["ADHSDK_ROOT"])
        assert not xcgen.needs_hub_client([SDK_PROJECT])


def test_the_real_project_yml_references():
    refs = xcgen.referenced_paths(
        Path(__file__).resolve().parent.parent / xcgen.PROJECT_DIR_REL / "project.yml"
    )
    assert SDK_PROJECT in refs["ADHSDK_ROOT"]
    assert CLIENT_PROJECT in refs["ADHSDK_ROOT"]
    assert SHARED_RUNTIME in refs["ADHSDK_ROOT"]
    assert len(refs["HOME"]) == 8


def test_own_submodule():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp) / "adhintegrations")
        own = make_adhsdk(repo / "external" / "adhsdk")
        assert xcgen.resolve_adhsdk_root(repo, ADHSDK_REFS) == own.resolve()
        value = xcgen.adhsdk_root_for_project(repo, repo / xcgen.PROJECT_DIR_REL, ADHSDK_REFS)
        assert value == "../../../external/adhsdk"


def test_sibling_in_consumer_external():
    with tempfile.TemporaryDirectory() as tmp:
        external = Path(tmp) / "consumer" / "external"
        repo = make_repo(external / "adhintegrations")
        sibling = make_adhsdk(external / "adhsdk")
        make_adhsdk(repo / "external" / "adhsdk")
        assert xcgen.resolve_adhsdk_root(repo, ADHSDK_REFS) == sibling.resolve()
        value = xcgen.adhsdk_root_for_project(repo, repo / xcgen.PROJECT_DIR_REL, ADHSDK_REFS)
        assert value == "../../../../adhsdk"


def test_sibling_without_xcodeproj_falls_back_to_own_submodule():
    with tempfile.TemporaryDirectory() as tmp:
        external = Path(tmp) / "consumer" / "external"
        repo = make_repo(external / "adhintegrations")
        make_adhsdk(external / "adhsdk", refs=[])
        own = make_adhsdk(repo / "external" / "adhsdk")
        assert xcgen.resolve_adhsdk_root(repo, ADHSDK_REFS) == own.resolve()


def test_sibling_without_client_project_falls_back_to_own_submodule():
    with tempfile.TemporaryDirectory() as tmp:
        external = Path(tmp) / "consumer" / "external"
        repo = make_repo(external / "adhintegrations")
        make_adhsdk(external / "adhsdk", refs=[SDK_PROJECT, SHARED_RUNTIME])
        own = make_adhsdk(repo / "external" / "adhsdk")
        assert xcgen.resolve_adhsdk_root(repo, ADHSDK_REFS) == own.resolve()


def test_adhsdk_root_flag_wins_over_a_valid_sibling():
    with tempfile.TemporaryDirectory() as tmp:
        external = Path(tmp) / "consumer" / "external"
        repo = make_repo(external / "adhintegrations")
        make_adhsdk(external / "adhsdk")
        make_adhsdk(repo / "external" / "adhsdk")
        chosen = make_adhsdk(external / "toolkit" / "external" / "adhsdk")
        assert xcgen.resolve_adhsdk_root(repo, ADHSDK_REFS, chosen) == chosen.resolve()
        value = xcgen.adhsdk_root_for_project(
            repo, repo / xcgen.PROJECT_DIR_REL, ADHSDK_REFS, chosen
        )
        assert value == "../../../../toolkit/external/adhsdk"
        home = make_home(Path(tmp) / "home")
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append((cmd, kwargs))
            return subprocess.CompletedProcess(cmd, 0)

        assert xcgen.main(["--repo", str(repo), "--adhsdk-root", str(chosen)],
                          home=home, run=fake_run) == 0
        assert calls[0][1]["env"]["ADHSDK_ROOT"] == "../../../../toolkit/external/adhsdk"


def test_adhsdk_root_flag_missing_a_reference_exits_2_and_names_it():
    with tempfile.TemporaryDirectory() as tmp:
        external = Path(tmp) / "consumer" / "external"
        repo = make_repo(external / "adhintegrations")
        make_adhsdk(external / "adhsdk")
        make_adhsdk(repo / "external" / "adhsdk")
        chosen = make_adhsdk(Path(tmp) / "elsewhere" / "adhsdk", refs=[SDK_PROJECT, SHARED_RUNTIME])
        try:
            xcgen.resolve_adhsdk_root(repo, ADHSDK_REFS, chosen)
        except xcgen.AdhsdkNotFound as error:
            assert str(CLIENT_PROJECT) in str(error)
            assert str(chosen.resolve()) in str(error)
            assert str((external / "adhsdk").resolve()) not in str(error)
            assert "--adhsdk-root" in str(error)
            assert "submodule update --init external/adhsdk" not in str(error)
        else:
            raise AssertionError("expected AdhsdkNotFound")
        home = make_home(Path(tmp) / "home")
        assert xcgen.main(["--repo", str(repo), "--adhsdk-root", str(chosen)],
                          home=home, run=no_xcodegen) == 2


def test_relative_adhsdk_root_resolves_against_the_current_directory():
    with tempfile.TemporaryDirectory() as tmp:
        consumer = Path(tmp) / "consumer"
        repo = make_repo(consumer / "external" / "adhintegrations")
        chosen = make_adhsdk(consumer / "external" / "toolkit" / "external" / "adhsdk")
        before = Path.cwd()
        os.chdir(consumer)
        try:
            relative = Path("external/toolkit/external/adhsdk")
            assert xcgen.resolve_adhsdk_root(repo, ADHSDK_REFS, relative) == chosen.resolve()
            value = xcgen.adhsdk_root_for_project(
                repo, repo / xcgen.PROJECT_DIR_REL, ADHSDK_REFS, relative
            )
            assert value == "../../../../toolkit/external/adhsdk"
        finally:
            os.chdir(before)


def test_version_prints_the_repo_version():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp) / "adhintegrations")
        (repo / "VERSION").write_text("1.2.3\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert xcgen.main(["--repo", str(repo), "--version"], run=no_xcodegen) == 0
        assert out.getvalue() == "xcgen.py 1.2.3\n"


def test_version_without_a_version_file_exits_2():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp) / "adhintegrations")
        assert xcgen.main(["--repo", str(repo), "--version"], run=no_xcodegen) == 2


def test_neither_exits_2():
    with tempfile.TemporaryDirectory() as tmp:
        external = Path(tmp) / "consumer" / "external"
        repo = make_repo(external / "adhintegrations")
        home = make_home(Path(tmp) / "home")
        make_adhsdk(external / "adhsdk", refs=[SDK_PROJECT])
        make_adhsdk(repo / "external" / "adhsdk", refs=[SDK_PROJECT, CLIENT_PROJECT])
        assert xcgen.main(["--repo", str(repo)], home=home, run=no_xcodegen) == 2
        assert not (repo / xcgen.PROJECT_DIR_REL / "ADHIntegrations.xcodeproj").exists()


def test_missing_generator_exits_2():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp) / "adhintegrations")
        home = make_home(Path(tmp) / "home")
        make_adhsdk(repo / "external" / "adhsdk", generated=False)
        assert xcgen.main(["--repo", str(repo)], home=home, run=no_xcodegen) == 2


def test_generator_runs_when_sources_are_missing():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_adhsdk(Path(tmp) / "adhsdk", generated=False)
        generator = root / xcgen.HUB_CLIENT_GENERATOR_REL
        generator.parent.mkdir(parents=True)
        generator.write_text(
            "from pathlib import Path\n"
            "for rel in %r:\n"
            "    p = Path(%r) / rel\n"
            "    p.parent.mkdir(parents=True, exist_ok=True)\n"
            "    p.write_text('// generated')\n"
            % ([str(r) for r in xcgen.HUB_CLIENT_GENERATED_REL], str(root))
        )
        xcgen.ensure_hub_client_sources(root)
        for rel in xcgen.HUB_CLIENT_GENERATED_REL:
            assert (root / rel).is_file()


def test_generator_that_writes_nothing_fails():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_adhsdk(Path(tmp) / "adhsdk", generated=False)
        generator = root / xcgen.HUB_CLIENT_GENERATOR_REL
        generator.parent.mkdir(parents=True)
        generator.write_text("pass\n")
        try:
            xcgen.ensure_hub_client_sources(root)
        except xcgen.XcgenError as error:
            assert "generate.py" in str(error)
        else:
            raise AssertionError("expected XcgenError")


def test_present_sources_skip_the_generator():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_adhsdk(Path(tmp) / "adhsdk")
        xcgen.ensure_hub_client_sources(root, run=no_xcodegen)


def test_missing_shared_package_exits_2_and_says_how_to_install():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp) / "adhintegrations")
        home = make_home(Path(tmp) / "home", refs=PACKAGE_REFS[:1])
        make_adhsdk(repo / "external" / "adhsdk")
        try:
            xcgen.check_shared_packages(home, PACKAGE_REFS)
        except xcgen.XcgenError as error:
            assert "AppAuth-iOS" in str(error)
            assert "GRDB.swift" not in str(error)
            assert xcgen.EXTERNALPACKAGES_REPO in str(error)
        else:
            raise AssertionError("expected XcgenError")
        tool = home / xcgen.EXTERNALPACKAGES_TOOL_REL
        tool.parent.mkdir(parents=True)
        tool.write_text("")
        try:
            xcgen.check_shared_packages(home, PACKAGE_REFS)
        except xcgen.XcgenError as error:
            assert "%s install" % tool in str(error)
        assert xcgen.main(["--repo", str(repo)], home=home, run=no_xcodegen) == 2


def test_everything_present_runs_xcodegen_with_adhsdk_root():
    with tempfile.TemporaryDirectory() as tmp:
        repo = make_repo(Path(tmp) / "adhintegrations")
        home = make_home(Path(tmp) / "home")
        make_adhsdk(repo / "external" / "adhsdk")
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append((cmd, kwargs))
            return subprocess.CompletedProcess(cmd, 0)

        assert xcgen.main(["--repo", str(repo)], home=home, run=fake_run) == 0
        assert calls[0][0][0] == "xcodegen"
        assert calls[0][1]["env"]["ADHSDK_ROOT"] == "../../../external/adhsdk"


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
