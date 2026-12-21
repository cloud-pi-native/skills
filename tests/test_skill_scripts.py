#!/usr/bin/env python3
"""Skill script contract tests (upstream test_skill_scripts pattern, stdlib).

Contract every skills/*/*/scripts/ file must satisfy:
- Python: main(argv=None) -> int with argparse --help, external calls only
  via subprocess.run (so tests can mock), sys.exit(main()) guard.
- Shell: bash-syntax clean, -h/--help prints usage and exits 0.
"""

import glob
import inspect
import io
import os
import runpy
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY_SCRIPTS = sorted(glob.glob(os.path.join(ROOT, "skills", "*", "*", "scripts", "*.py")))
SH_SCRIPTS = sorted(glob.glob(os.path.join(ROOT, "skills", "*", "*", "scripts", "*.sh")))


def load(path):
    """Load a script as a namespace; hyphenated names are not importable."""
    return SimpleNamespace(**runpy.run_path(path))


class PyScripts(unittest.TestCase):
    def test_the_catalog_still_has_scripts(self):
        self.assertTrue(PY_SCRIPTS)

    def test_every_script_answers_help_over_subprocess(self):
        for script in PY_SCRIPTS:
            with self.subTest(script=os.path.relpath(script, ROOT)):
                answer = subprocess.run(
                    [sys.executable, script, "--help"],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(answer.returncode, 0, answer.stderr)
                self.assertIn("usage:", answer.stdout)

    def test_every_main_takes_argv_and_help_exits_zero_in_process(self):
        for script in PY_SCRIPTS:
            with self.subTest(script=os.path.relpath(script, ROOT)):
                ns = load(script)
                self.assertTrue(callable(ns.main), "no main()")
                self.assertIn(
                    "argv", inspect.signature(ns.main).parameters,
                    "main must take argv so tests can drive it in process",
                )
                buf = io.StringIO()
                with redirect_stdout(buf), self.assertRaises(SystemExit) as cm:
                    ns.main(["--help"])
                self.assertEqual(cm.exception.code, 0)
                self.assertIn("usage:", buf.getvalue())


class PushScriptBehavior(unittest.TestCase):
    """In-process behavioral test with a mocked subprocess.run (the gh
    fixture pattern): drive push.py end to end and assert the call list."""

    def test_push_uses_push_as_identity_and_restores_the_operator(self):
        ns = load(os.path.join(
            ROOT, "skills", "productivity", "cpn-context", "scripts", "push.py"))
        calls = []
        state = {"login": "operator"}

        def fake_run(cmd, **_kwargs):
            cmd = list(cmd)
            calls.append(cmd)
            if cmd[:3] == ["gh", "api", "user"]:
                return subprocess.CompletedProcess(cmd, 0, stdout=state["login"] + "\n")
            if cmd[:5] == ["gh", "auth", "switch", "--hostname", "github.com"]:
                state["login"] = cmd[-1]
                return subprocess.CompletedProcess(cmd, 0, stdout="")
            if cmd[:2] == ["jj", "log"]:
                return subprocess.CompletedProcess(cmd, 0, stdout="c1\n")
            if cmd[:2] == ["gh", "pr"]:
                return subprocess.CompletedProcess(
                    cmd, 0, stdout="https://example.test/o/r/pull/1\n")
            if cmd[:2] == ["gh", "api"]:
                return subprocess.CompletedProcess(cmd, 0, stdout="c1\n")
            return subprocess.CompletedProcess(cmd, 0, stdout="")

        with mock.patch.object(ns.subprocess, "run", side_effect=fake_run):
            rc = ns.main([
                "--repo", "o/r", "--branch", "b", "--push-as", "agent",
                "--title", "t", "--body-file", "f",
            ])
        self.assertEqual(rc, 0)
        joined = list(calls)
        self.assertIn(
            ["gh", "auth", "switch", "--hostname", "github.com", "--user", "agent"],
            joined)
        self.assertIn(
            ["gh", "auth", "switch", "--hostname", "github.com", "--user", "operator"],
            joined, "the finally-restore switch must run")
        pr_create = next(c for c in joined if c[:2] == ["gh", "pr"])
        self.assertIn("--draft", pr_create)
        self.assertIn("--repo", pr_create)
        self.assertEqual(state["login"], "operator", "identity restored after push")


class ShellScripts(unittest.TestCase):
    def test_the_catalog_still_has_shell_scripts(self):
        self.assertTrue(SH_SCRIPTS)

    def test_bash_syntax_is_clean(self):
        for script in SH_SCRIPTS:
            with self.subTest(script=os.path.relpath(script, ROOT)):
                answer = subprocess.run(
                    ["bash", "-n", script], capture_output=True, text=True)
                self.assertEqual(answer.returncode, 0, answer.stderr)

    def test_help_flag_prints_usage_without_touching_the_api(self):
        for script in SH_SCRIPTS:
            with self.subTest(script=os.path.relpath(script, ROOT)):
                answer = subprocess.run(
                    ["bash", script, "--help"], capture_output=True, text=True)
                self.assertEqual(answer.returncode, 0, answer.stderr)
                self.assertIn("Usage:", answer.stdout)
                self.assertNotIn("gh ", answer.stdout)


if __name__ == "__main__":
    unittest.main()
