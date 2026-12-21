#!/usr/bin/env python3
"""Behavioral tests for cpn-triage scripts (ported from upstream
tests/test_scan_untriaged.py + tests/test_discover_metadata.py)."""

import io
import json
import os
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from typing import Any

from helpers import fake_gh, load_script

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRIAGE = os.path.join(
    ROOT, "skills", "software-development", "cpn-triage", "scripts"
)
SCAN = os.path.join(TRIAGE, "scan-untriaged.py")
DISCOVER = os.path.join(TRIAGE, "discover-metadata.py")

ISSUE = {
    "number": 2,
    "body": "Body",
    "type": {"name": "Bug"},
    "labels": [{"name": "bug"}],
    "assignees": [{"login": "a"}],
    "issue_field_values": [],
}


def cp(
    cmd: list, returncode: int, stdout: str = "", stderr: str = ""
) -> subprocess.CompletedProcess:

    return subprocess.CompletedProcess(
        cmd, returncode, stdout=stdout, stderr=stderr
    )


class ScanUntriaged(unittest.TestCase):
    def test_a_gap_is_only_what_the_repo_supports(self: Any) -> None:
        gaps_for = load_script(SCAN).gaps_for
        pr = dict(ISSUE, pull_request={}, type=None, issue_field_values=None)
        self.assertEqual(
            gaps_for(dict(pr, labels=[], assignees=[]), 1, 1),
            ["labels", "assignee"],
        )
        self.assertEqual(gaps_for(ISSUE, 1, 0), [])
        self.assertEqual(
            gaps_for(dict(ISSUE, issue_field_values=None), 1, 1), ["fields"]
        )
        for empty in (None, "", " \n "):
            self.assertEqual(gaps_for(dict(ISSUE, body=empty), 1, 0), ["body"])
        stripped = dict(ISSUE, labels=[], assignees=[], type=None)
        self.assertEqual(gaps_for(stripped, 0, 0), ["labels", "assignee"])

    def test_lists_each_item_with_its_missing_classes(self: Any) -> None:

        scan_untriaged = load_script(SCAN)
        results = [
            cp([], 0, stdout='[{"is_enabled": true}, {"is_enabled": false}]'),
            cp([], 0, stdout="[]"),
            cp(
                [],
                0,
                stdout=json.dumps(
                    [
                        dict(ISSUE, number=11, assignees=[]),
                        dict(ISSUE, number=12, pull_request={}, labels=[]),
                    ]
                ),
            ),
        ]
        buf = io.StringIO()
        with fake_gh(results) as gh, redirect_stdout(buf):
            rc = scan_untriaged.main(["o/r"])
        self.assertEqual(rc, 0)
        self.assertEqual(
            buf.getvalue().splitlines(),
            [
                "# classes: type=1 fields=0",
                "11\tissue\tassignee",
                "12\tpr\tlabels",
            ],
        )
        self.assertEqual(
            gh.calls[2],
            [
                "gh",
                "api",
                "--paginate",
                "repos/o/r/issues?state=open&per_page=100",
            ],
        )

    def test_a_failed_gh_call_exits_one_with_its_stderr(self: Any) -> None:

        results = [
            cp([], 0, stdout="[]"),
            cp([], 0, stdout="[]"),
            cp([], 1, stderr="gh: no access"),
        ]
        buf, err = io.StringIO(), io.StringIO()
        with fake_gh(results), redirect_stdout(buf), redirect_stderr(err):
            rc = load_script(SCAN).main(["o/r"])
        self.assertEqual(rc, 1)
        self.assertEqual(err.getvalue(), "gh: no access\n")

    def test_a_call_without_arguments_is_a_usage_error(self: Any) -> None:

        err = io.StringIO()
        with redirect_stderr(err), self.assertRaises(SystemExit) as cm:
            load_script(SCAN).main([])
        self.assertEqual(cm.exception.code, 2)
        self.assertIn("usage:", err.getvalue())


class DiscoverMetadata(unittest.TestCase):
    def test_prints_each_class_and_names_an_absent_one(self: Any) -> None:
        discover_metadata = load_script(DISCOVER)
        results = [
            cp([], 0, stdout='[{"name": "bug", "description": "Broken"}]'),
            cp([], 0, stdout='{"projects": [{"number": 5, "title": "Board"}]}'),
            cp([], 0, stdout="alice\n"),
            cp(
                [],
                0,
                stdout='[{"name": "Bug", "is_enabled": true},'
                ' {"name": "Task", "is_enabled": false}]',
            ),
            cp([], 1, stderr="HTTP 404: Not Found"),
        ]
        buf = io.StringIO()
        with fake_gh(results) as gh, redirect_stdout(buf):
            rc = discover_metadata.main(["o/r"])
        self.assertEqual(rc, 0)
        self.assertEqual(
            buf.getvalue().splitlines(),
            [
                "== labels ==",
                "bug\tBroken",
                "== milestones ==",
                "not a triage class — assigned by cpn-plan / cpn-milestone",
                "== projects (owner) ==",
                "5\tBoard",
                "== assignees ==",
                "== issue types (enabled) ==",
                "Bug",
                "== org issue fields ==",
                "no org issue fields",
            ],
        )
        self.assertEqual(
            gh.calls[0],
            [
                "gh",
                "label",
                "list",
                "--repo",
                "o/r",
                "--limit",
                "200",
                "--json",
                "name,description",
            ],
        )
        self.assertEqual(
            gh.calls[2],
            [
                "gh",
                "api",
                "--paginate",
                "repos/o/r/assignees",
                "--jq",
                ".[].login",
            ],
        )

    def test_a_missing_or_empty_repo_is_a_usage_error(self: Any) -> None:

        for argv in ([], [""]):
            with self.subTest(argv=argv), self.assertRaises(SystemExit) as cm:
                load_script(DISCOVER).main(argv)
            self.assertEqual(cm.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
