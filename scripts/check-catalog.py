#!/usr/bin/env python3
"""Validate the skills catalog: manifests, frontmatter, and migrated paths."""

import json
import os
import re
import sys
from typing import NoReturn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fail(msg: str) -> NoReturn:
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(1)


def frontmatter(skill_dir: str) -> dict:
    """Minimal YAML-subset parse of the SKILL.md frontmatter (no PyYAML)."""
    with open(os.path.join(skill_dir, "SKILL.md"), encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        fail(f"{skill_dir}: SKILL.md has no YAML frontmatter")
    fm = {}
    lines = m.group(1).split("\n")
    i = 0
    while i < len(lines):
        km = re.match(r"^([A-Za-z_]+):\s*(.*)$", lines[i])
        if not km:
            i += 1
            continue
        key, val = km.group(1), km.group(2).strip()
        if val == "" or val in (">", "|", ">-", "|-"):
            buf = []
            j = i + 1
            while j < len(lines) and (
                lines[j].startswith((" ", "\t")) or not lines[j].strip()
            ):
                if lines[j].strip():
                    buf.append(lines[j].strip())
                j += 1
            val = " ".join(buf)
            i = j
        fm[key] = val.strip('"').strip("'")
        i += 1
    return fm


def main() -> None:
    with open(os.path.join(ROOT, "skills.json"), encoding="utf-8") as f:
        catalog = json.load(f)
    with open(os.path.join(ROOT, "package.json"), encoding="utf-8") as f:
        pkg = json.load(f)

    if catalog.get("name") != "cloud-pi-native/skills":
        fail("skills.json name must be cloud-pi-native/skills")

    pkg_skills = pkg.get("agents", {}).get("skills", [])
    if pkg_skills != catalog["skills"]:
        fail("package.json agents.skills must match skills.json skills")

    seen = set()
    for entry in catalog["skills"]:
        name, path = entry["name"], entry["path"]
        skill_dir = os.path.join(ROOT, path)
        if not os.path.isdir(skill_dir):
            fail(f"{name}: missing directory {path}")
        if name in seen:
            fail(f"{name}: duplicate manifest entry")
        seen.add(name)
        fm = frontmatter(skill_dir)
        if fm.get("name") != name:
            fail(
                f"{name}: frontmatter name {fm.get('name')!r}"
                f" != directory {name!r}"
            )
        desc = fm.get("description", "")
        if not desc:
            fail(f"{name}: empty description")
        if len(desc) > 200:
            print(
                f"WARN: {name}: description over 200 characters ({len(desc)})"
            )
        if not desc.startswith(("Use when", "À utiliser quand")):
            print(
                f"WARN: {name}: description does not start with"
                f" 'Use when' ({desc[:40]!r})"
            )
        if entry.get("description") != desc:
            fail(f"{name}: manifest description differs from frontmatter")

    on_disk = set()
    skills_root = os.path.join(ROOT, "skills")
    for cat in os.listdir(skills_root):
        for name in os.listdir(os.path.join(skills_root, cat)):
            if os.path.isdir(os.path.join(skills_root, cat, name)):
                on_disk.add(name)
    if on_disk != seen:
        fail(
            f"manifest/tree mismatch: only on disk {sorted(on_disk - seen)}, "
            f"only in manifest {sorted(seen - on_disk)}"
        )

    # scanned scope: skill trees, docs, CI, root docs — everything but the
    # checker itself (it carries the patterns)
    scan_files = []
    for base in (
        skills_root,
        os.path.join(ROOT, "docs"),
        os.path.join(ROOT, ".github"),
    ):
        for root, dirs, files in os.walk(base):
            dirs[:] = [
                d for d in dirs if d not in ("__pycache__", ".ruff_cache")
            ]
            scan_files += [os.path.join(root, fn) for fn in files]
    scan_files += [
        os.path.join(ROOT, f)
        for f in ("README.md", "AGENTS.md")
        if os.path.isfile(os.path.join(ROOT, f))
    ]
    for p in scan_files:
        with open(p, "rb") as f:
            data = f.read()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        rel = os.path.relpath(p, ROOT)
        if re.search(r"(?<!~/)\.agents/skills/cpn-", text):
            fail(f"{rel}: stale .agents/skills/cpn-* path (migration leftover)")
        # shikanime-org leftovers must not re-enter this catalog. The bare
        # `shikanime` gh login and the automata@shikanime.studio bot trailer
        # are cloud-pi-native identities (console uses both) and stay allowed.
        if re.search(
            r"shikanime-labs|shikanime-studio|[Ss]hikanime Org"
            r"|references/shikanime\.md",
            text,
        ):
            fail(f"{rel}: shikanime-org leftover (migration residue)")
        # cloud-pi-native works on plain git; prescriptive jj commands must
        # not re-enter the catalog
        if re.search(
            r"\bjj (workspace|bookmark|restack|git|rebase|new|edit|squash"
            r"|describe|resolve|abandon|sign|log|diff|status|file|config"
            r"|metaedit|show)\b",
            text,
        ):
            fail(f"{rel}: jj command in a cloud-pi-native catalog (use git)")

    check_references_reachable(skills_root)
    check_cross_skill_pointers(skills_root)

    print(f"OK: {len(seen)} skills, manifests consistent")


def check_references_reachable(skills_root: str) -> None:
    """Every references/*.md must be reachable from SKILL.md through explicit
    pointers — directly or via a chained reference (a.md -> b.md)."""
    for cat in os.listdir(skills_root):
        for name in os.listdir(os.path.join(skills_root, cat)):
            d = os.path.join(skills_root, cat, name)
            refs = os.path.join(d, "references")
            skill_md = os.path.join(d, "SKILL.md")
            if not os.path.isfile(skill_md) or not os.path.isdir(refs):
                continue
            ref_files = [f for f in os.listdir(refs) if f.endswith(".md")]
            if not ref_files:
                continue

            def mentions(
                path: str, ref_files: list[str] = ref_files
            ) -> set[str]:
                with open(path, encoding="utf-8") as f:
                    text = f.read()
                return {
                    r
                    for r in ref_files
                    if re.search(
                        r"(?<![\w/.-])(?:references/)?"
                        + re.escape(r)
                        + r"(?![\w-])",
                        text,
                    )
                }

            graph = {"SKILL.md": mentions(skill_md)}
            for r in ref_files:
                graph[r] = mentions(os.path.join(refs, r))
            seen, stack = set(), ["SKILL.md"]
            while stack:
                cur = stack.pop()
                if cur in seen:
                    continue
                seen.add(cur)
                stack.extend(graph.get(cur, ()))
            missing = [r for r in ref_files if r not in seen]
            if missing:
                fail(f"{d}: references not reachable from SKILL.md:")
                fail(f"  {sorted(missing)}")


def check_cross_skill_pointers(skills_root: str) -> None:
    """A pointer into another skill (`cpn-x` `references/y.md`) must name a
    file that exists there."""
    dirs = {
        name: os.path.join(skills_root, cat, name)
        for cat in os.listdir(skills_root)
        for name in os.listdir(os.path.join(skills_root, cat))
    }
    pointer = re.compile(
        r"`?(cpn-[a-z]+(?:-[a-z]+)*)`?(?:/|\s*→\s*|\s+\(?)"
        r"`?((?:references|scripts)/[\w.-]+\.(?:md|py))"
    )
    dead = []
    for name, skill_dir in dirs.items():
        for root, _dirs, files in os.walk(skill_dir):
            for fn in files:
                if not fn.endswith(".md"):
                    continue
                with open(os.path.join(root, fn), encoding="utf-8") as f:
                    text = f.read()
                for owner, target in pointer.findall(text):
                    if not os.path.isfile(
                        os.path.join(dirs.get(owner, ""), target)
                    ):
                        dead.append(f"{name}/{fn} -> {owner}/{target}")
    if dead:
        fail("dead cross-skill pointers: " + ", ".join(sorted(set(dead))))


if __name__ == "__main__":
    main()
