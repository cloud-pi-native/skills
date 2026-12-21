#!/usr/bin/env python3
"""Behavioral tests for cpn-context/scripts/push.py (per-skill test file)."""

import os
import subprocess
import unittest
from typing import Any
from unittest import mock

from helpers import load_script

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUSH = os.path.join(
    ROOT, "skills", "productivity", "cpn-context", "scripts", "push.py"
)


class PushScript(unittest.TestCase):
    def test_push_uses_push_as_identity_and_restores_the_operator(
        self: Any,
    ) -> None:
        ns = load_script(PUSH)
        calls: list[list[str]] = []
        state = {"login": "operator"}

        def fake_run(cmd: list, **_kwargs: Any) -> subprocess.CompletedProcess:

            cmd = list(cmd)
            calls.append(cmd)
            if cmd[:3] == ["gh", "api", "user"]:
                return subprocess.CompletedProcess(
                    cmd, 0, stdout=state["login"] + "\n"
                )
            if cmd[:5] == ["gh", "auth", "switch", "--hostname", "github.com"]:
                state["login"] = cmd[-1]
                return subprocess.CompletedProcess(cmd, 0, stdout="")
            if cmd[:2] == ["git", "rev-list"]:
                return subprocess.CompletedProcess(cmd, 0, stdout="1\n")
            if cmd[:2] == ["git", "rev-parse"]:
                return subprocess.CompletedProcess(cmd, 0, stdout="c1\n")
            if cmd[:2] == ["gh", "pr"]:
                return subprocess.CompletedProcess(
                    cmd, 0, stdout="https://example.test/o/r/pull/1\n"
                )
            if cmd[:2] == ["gh", "api"]:
                return subprocess.CompletedProcess(cmd, 0, stdout="c1\n")
            return subprocess.CompletedProcess(cmd, 0, stdout="")

        with mock.patch.object(ns.subprocess, "run", side_effect=fake_run):
            rc = ns.main(
                [
                    "--repo",
                    "o/r",
                    "--branch",
                    "b",
                    "--push-as",
                    "agent",
                    "--title",
                    "t",
                    "--body-file",
                    "f",
                ]
            )
        self.assertEqual(rc, 0)
        self.assertIn(
            [
                "gh",
                "auth",
                "switch",
                "--hostname",
                "github.com",
                "--user",
                "agent",
            ],
            calls,
        )
        self.assertIn(
            [
                "gh",
                "auth",
                "switch",
                "--hostname",
                "github.com",
                "--user",
                "operator",
            ],
            calls,
            "the finally-restore switch must run",
        )
        pr_create = next(c for c in calls if c[:2] == ["gh", "pr"])
        self.assertIn("--draft", pr_create)
        self.assertIn("--repo", pr_create)
        self.assertEqual(
            state["login"], "operator", "identity restored after push"
        )


if __name__ == "__main__":
    unittest.main()
