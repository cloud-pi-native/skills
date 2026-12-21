#!/usr/bin/env python3
import argparse
import subprocess
import sys
from typing import Any


def capture(*cmd: str) -> None:
    return subprocess.run(list(cmd), check=True, capture_output=True, text=True)


def login() -> None:
    return capture("gh", "api", "user", "--jq", ".login").stdout.strip()


def commit_count(base_ref: str, change: str) -> int:
    proc = capture("git", "rev-list", "--count", f"{base_ref}..{change}")
    return int(proc.stdout.strip())


def head_sha(change: str) -> str:
    return capture("git", "rev-parse", change).stdout.strip()


def push(
    repo: str,
    branch: str,
    change: str,
    base: str,
    push_as: Any,
    pull: tuple = (),
) -> None:
    start = login()
    above = commit_count(f"{base}@origin", change)
    if above != 1:
        print(
            f"STOP: {above} commits sit above {base}, and a landing pushes one"
        )
        return None
    head = head_sha(change)
    created = ""
    try:
        capture(
            "gh",
            "auth",
            "switch",
            "--hostname",
            "github.com",
            "--user",
            push_as,
        )
        if login() != push_as:
            print(f"STOP: gh runs as {login()}, not as {push_as}")
            return None
        capture("git", "branch", "-f", branch, change)
        capture("git", "push", "origin", f"{branch}:{branch}")
        if pull:
            opened = capture(
                "gh",
                "pr",
                "create",
                "--repo",
                repo,
                "--base",
                base,
                "--head",
                branch,
                *pull,
            )
            created = opened.stdout.strip().splitlines()[-1]
    finally:
        capture(
            "gh", "auth", "switch", "--hostname", "github.com", "--user", start
        )
    remote = capture(
        "gh",
        "api",
        f"repos/{repo}/git/ref/heads/{branch}",
        "--jq",
        ".object.sha",
    ).stdout.strip()
    if remote != head:
        print(
            f"STOP: the remote head {remote[:12]} is not the local commit {head[:12]}"
        )
        return None
    print(f"pushed {branch} as {push_as}: {head}")
    if created:
        print("pull: " + created)
    return head


def main(argv: Any = None) -> None:
    parser = argparse.ArgumentParser(
        description="Push one commit as a branch under a chosen gh identity,"
        " then open its pull request under the same identity."
    )
    parser.add_argument("--repo", required=True, help="owner/name")
    parser.add_argument("--branch", required=True)
    parser.add_argument(
        "--push-as", required=True, help="gh account that pushes"
    )
    parser.add_argument("--change", default="@")
    parser.add_argument("--base", default="main")
    parser.add_argument("--title", help="title of the pull request to open")
    parser.add_argument("--body-file", help="body of the pull request to open")
    parser.add_argument(
        "--ready", action="store_true", help="open ready instead of as a draft"
    )
    parser.add_argument("--label", action="append", default=[])
    parser.add_argument("--assignee")
    args = parser.parse_args(argv)
    if args.title and not args.body_file:
        parser.error("--title needs --body-file")
    pull = (
        [
            "--title",
            args.title,
            "--body-file",
            args.body_file,
            *([] if args.ready else ["--draft"]),
            *[part for label in args.label for part in ("--label", label)],
            *(["--assignee", args.assignee] if args.assignee else []),
        ]
        if args.title
        else []
    )
    try:
        pushed = push(
            args.repo, args.branch, args.change, args.base, args.push_as, pull
        )
        return 0 if pushed else 1
    except subprocess.CalledProcessError as err:
        print((err.stdout + err.stderr)[-1200:])
        return 1


if __name__ == "__main__":
    sys.exit(main())
