import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adhsdk_web  # noqa: E402


def make_root(with_web=True):
    root = Path(tempfile.mkdtemp())
    (root / "VERSION").write_text("1.2.3\n")
    if with_web:
        web = root / adhsdk_web.WEB_REL
        web.mkdir(parents=True)
        (web / "package.json").write_text("{}")
    return root


def run_main(root, fake):
    out = io.StringIO()
    with redirect_stdout(out):
        code = adhsdk_web.main(["--root", str(root)], run=fake)
    return code, json.loads(out.getvalue())


class AdhsdkWebTest(unittest.TestCase):
    def test_runs_install_then_build_in_the_web_workspace(self):
        root = make_root()
        fake = mock.Mock(return_value=subprocess.CompletedProcess([], 0))
        code, report = run_main(root, fake)
        self.assertEqual(code, 0)
        self.assertTrue(report["ok"])
        cmds = [c.args[0] for c in fake.call_args_list]
        self.assertEqual(cmds[0], ["pnpm", "install", "--frozen-lockfile"])
        self.assertEqual(cmds[1][0], "pnpm")
        self.assertEqual(cmds[1][-2:], ["run", "build"])
        for call in fake.call_args_list:
            self.assertEqual(call.kwargs["cwd"], (root / adhsdk_web.WEB_REL).resolve())

    def test_every_package_gets_a_dependency_filter(self):
        build = adhsdk_web.commands()[1]
        filters = [build[i + 1] for i, a in enumerate(build) if a == "--filter"]
        self.assertEqual(filters, [p + "..." for p in adhsdk_web.ADHSDK_PACKAGES])

    def test_missing_submodule_exits_2_with_error(self):
        fake = mock.Mock()
        code, report = run_main(make_root(with_web=False), fake)
        self.assertEqual(code, 2)
        self.assertIn("git submodule update --init external/adhsdk", report["error"])
        fake.assert_not_called()

    def test_failing_install_skips_the_build(self):
        fake = mock.Mock(return_value=subprocess.CompletedProcess([], 1))
        code, report = run_main(make_root(), fake)
        self.assertEqual(code, 1)
        self.assertFalse(report["ok"])
        self.assertEqual(len(report["steps"]), 1)
        self.assertEqual(fake.call_count, 1)

    def test_pnpm_missing_prints_a_failed_step_not_a_traceback(self):
        fake = mock.Mock(side_effect=FileNotFoundError(2, "No such file or directory", "pnpm"))
        code, report = run_main(make_root(), fake)
        self.assertEqual(code, 1)
        self.assertFalse(report["ok"])
        self.assertIn("pnpm", report["error"])
        self.assertEqual(len(report["steps"]), 1)
        self.assertIsNone(report["steps"][0]["exit"])
        self.assertIn("No such file or directory", report["steps"][0]["error"])
        self.assertEqual(fake.call_count, 1)

    def test_stderr_without_fileno_prints_a_failed_step(self):
        fake = mock.Mock(side_effect=io.UnsupportedOperation("fileno"))
        code, report = run_main(make_root(), fake)
        self.assertEqual(code, 1)
        self.assertFalse(report["ok"])
        self.assertIn("fileno", report["error"])
        self.assertIsNone(report["steps"][0]["exit"])

    def test_successful_run_has_no_error_key(self):
        fake = mock.Mock(return_value=subprocess.CompletedProcess([], 0))
        _, report = run_main(make_root(), fake)
        self.assertNotIn("error", report)


if __name__ == "__main__":
    unittest.main()
