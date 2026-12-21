#!/usr/bin/env python3
"""Generic contract for every skills/*/*/scripts/ file (strict, tested):

- Python: main(argv=None) -> int with argparse --help, external calls only
  via subprocess.run (so tests can mock them), sys.exit(main()) guard.
- No shell scripts remain: everything scriptable is Python under test.
"""

import glob
import inspect
import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from typing import Any

from helpers import load_script

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY_SCRIPTS = sorted(
    glob.glob(os.path.join(ROOT, "skills", "*", "*", "scripts", "*.py"))
)
SH_SCRIPTS = sorted(
    glob.glob(os.path.join(ROOT, "skills", "*", "*", "scripts", "*.sh"))
)


class PyScriptContract(unittest.TestCase):
    def test_the_catalog_still_has_scripts(self: Any) -> None:
        self.assertTrue(PY_SCRIPTS)

    def test_no_shell_scripts_remain(self: Any) -> None:

        self.assertEqual(SH_SCRIPTS, [], f"shell scripts left: {SH_SCRIPTS}")

    def test_every_script_answers_help_over_subprocess(self: Any) -> None:

        for script in PY_SCRIPTS:
            with self.subTest(script=os.path.relpath(script, ROOT)):
                answer = subprocess.run(  # noqa: S603 — current interpreter on a repo script
                    [sys.executable, script, "--help"],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(answer.returncode, 0, answer.stderr)
                self.assertIn("usage:", answer.stdout)

    def test_every_main_takes_argv_and_help_exits_zero_in_process(
        self: Any,
    ) -> None:

        for script in PY_SCRIPTS:
            with self.subTest(script=os.path.relpath(script, ROOT)):
                ns = load_script(script)
                self.assertTrue(callable(ns.main), "no main()")
                self.assertIn(
                    "argv",
                    inspect.signature(ns.main).parameters,
                    "main must take argv so tests can drive it in process",
                )
                buf = io.StringIO()
                with redirect_stdout(buf), self.assertRaises(SystemExit) as cm:
                    ns.main(["--help"])
                self.assertEqual(cm.exception.code, 0)
                self.assertIn("usage:", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
