#!/usr/bin/env python3
"""Catalog tests: run the checker on the live repo and on tampered fixtures."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from typing import Any

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKER = os.path.join(ROOT, "scripts", "check-catalog.py")


def run_checker(root: str) -> subprocess.CompletedProcess:
    return subprocess.run(  # noqa: S603 — trusted interpreter
        [sys.executable, os.path.join(root, "scripts", "check-catalog.py")],
        capture_output=True,
        text=True,
    )


def write_fixture(
    root: Any,
    skill_dir: bool = True,
    manifest_desc: str = "Use when demoing things",
    body: str = "# Demo\n",
    ref_file: Any = None,
) -> None:
    """Minimal catalog tree + a copy of the checker, so the checker's ROOT
    resolves to the fixture."""
    os.makedirs(os.path.join(root, "scripts"))
    shutil.copy(CHECKER, os.path.join(root, "scripts", "check-catalog.py"))
    entry = {
        "name": "demo",
        "path": "skills/devops/demo",
        "description": manifest_desc,
    }
    with open(os.path.join(root, "skills.json"), "w", encoding="utf-8") as f:
        json.dump({"name": "cloud-pi-native/skills", "skills": [entry]}, f)
    with open(os.path.join(root, "package.json"), "w", encoding="utf-8") as f:
        json.dump({"agents": {"skills": [entry]}}, f)
    if skill_dir:
        d = os.path.join(root, "skills", "devops", "demo")
        os.makedirs(d)
        with open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8") as f:
            f.write(
                "---\nname: demo\ndescription: Use when demoing things\n"
                "license: Apache-2.0\n---\n" + body
            )
        if ref_file:
            os.makedirs(os.path.join(d, "references"))
            with open(
                os.path.join(d, "references", ref_file), "w", encoding="utf-8"
            ) as f:
                f.write("# Foo\n")


class LiveRepo(unittest.TestCase):
    def test_checker_passes_on_the_repo(self: Any) -> None:
        r = run_checker(ROOT)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("OK:", r.stdout)

    def test_every_skill_dir_has_a_skill_md(self: Any) -> None:
        for cat in os.listdir(os.path.join(ROOT, "skills")):
            for name in os.listdir(os.path.join(ROOT, "skills", cat)):
                p = os.path.join(ROOT, "skills", cat, name, "SKILL.md")
                self.assertTrue(os.path.isfile(p), f"missing {p}")

    def test_skill_md_bodies_under_size_budget(self: Any) -> None:
        for cat in os.listdir(os.path.join(ROOT, "skills")):
            for name in os.listdir(os.path.join(ROOT, "skills", cat)):
                p = os.path.join(ROOT, "skills", cat, name, "SKILL.md")
                if os.path.isfile(p):
                    # 25k/50k char budget (authoring practices)
                    size = os.path.getsize(p)
                    self.assertLess(
                        size, 50_000, f"{p}: {size} chars over the hard ceiling"
                    )


class CheckerFixtures(unittest.TestCase):
    def test_missing_directory_fails(self: Any) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write_fixture(tmp, skill_dir=False)
            r = run_checker(tmp)
            self.assertEqual(r.returncode, 1)
            self.assertIn("missing directory", r.stderr)

    def test_description_mismatch_fails(self: Any) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write_fixture(tmp, manifest_desc="Use when something else")
            r = run_checker(tmp)
            self.assertEqual(r.returncode, 1)
            self.assertIn("differs from frontmatter", r.stderr)

    def test_unpointed_reference_fails(self: Any) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write_fixture(tmp, ref_file="foo.md")
            r = run_checker(tmp)
            self.assertEqual(r.returncode, 1)
            self.assertIn("not reachable", r.stderr)

    def test_jj_command_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write_fixture(
                tmp, body="# Demo\n\nRun `jj workspace add ../x` first.\n"
            )
            r = run_checker(tmp)
            self.assertEqual(r.returncode, 1)
            self.assertIn("use git", r.stderr)

    def test_shikanime_org_leftover_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write_fixture(
                tmp, body="# Demo\n\nSee shikanime-labs/skills upstream.\n"
            )
            r = run_checker(tmp)
            self.assertEqual(r.returncode, 1)
            self.assertIn("shikanime-org leftover", r.stderr)

    def test_pointed_reference_passes(self: Any) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write_fixture(
                tmp,
                ref_file="foo.md",
                body="# Demo\n\nRead `references/foo.md` when foobar.\n",
            )
            r = run_checker(tmp)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)

    def test_dead_cross_skill_pointer_fails(self) -> None:
        for pointer in (
            "`cpn-gone` `references/foo.md`",
            "`cpn-gone/references/foo.md`",
            "`cpn-gone` → `references/foo.md`",
        ):
            with tempfile.TemporaryDirectory() as tmp:
                write_fixture(tmp, body=f"# Demo\n\nRead {pointer}.\n")
                r = run_checker(tmp)
                self.assertEqual(r.returncode, 1)
                self.assertIn("dead cross-skill pointers", r.stderr)


if __name__ == "__main__":
    unittest.main()
