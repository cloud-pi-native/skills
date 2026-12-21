#!/usr/bin/env python3
"""Validate the skills catalog: manifests, frontmatter, and migrated paths."""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fail(msg):
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(1)


def frontmatter(skill_dir):
    with open(os.path.join(skill_dir, "SKILL.md"), encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        fail(f"{skill_dir}: SKILL.md has no YAML frontmatter")
    import yaml

    return yaml.safe_load(m.group(1))


def main():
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
            fail(f"{name}: frontmatter name {fm.get('name')!r} != directory {name!r}")
        desc = fm.get("description", "")
        if not desc:
            fail(f"{name}: empty description")
        if len(desc) > 200:
            print(f"WARN: {name}: description over 200 characters ({len(desc)})")
        if not desc.startswith(("Use when", "À utiliser quand")):
            print(f"WARN: {name}: description does not start with 'Use when' ({desc[:40]!r})")
        if entry.get("description") != desc:
            fail(f"{name}: manifest description differs from frontmatter")

    on_disk = set()
    skills_root = os.path.join(ROOT, "skills")
    for cat in os.listdir(skills_root):
        for name in os.listdir(os.path.join(skills_root, cat)):
            if os.path.isdir(os.path.join(skills_root, cat, name)):
                on_disk.add(name)
    if on_disk != seen:
        fail(f"manifest/tree mismatch: only on disk {sorted(on_disk - seen)}, "
             f"only in manifest {sorted(seen - on_disk)}")

    for root, dirs, files in os.walk(skills_root):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for fn in files:
            p = os.path.join(root, fn)
            with open(p, "rb") as f:
                data = f.read()
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                continue
            if re.search(r"\.agents/skills/cpn-", text):
                fail(f"{os.path.relpath(p, ROOT)}: stale .agents/skills/cpn-* path (migration leftover)")
            for m in re.finditer(r"references/shikanime\.md", text):
                if os.path.exists(os.path.join(ROOT, os.path.relpath(p, ROOT).split("/")[0],
                                               "references", "cloud-pi-native.md")):
                    fail(f"{os.path.relpath(p, ROOT)}: references/shikanime.md pointer in a skill "
                         "that ships references/cloud-pi-native.md")

    print(f"OK: {len(seen)} skills, manifests consistent")


if __name__ == "__main__":
    main()
