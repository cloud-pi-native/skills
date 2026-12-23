---
name: cpn-converge
description:
  "Use when a branch stack needs  onto moved main, conflicts or divergent changes block the repo, or a PR's review threads, DoD ledger, and red required checks need reconciliation before landing."
version: 0.6.1
author: Automata
license: Apache-2.0
metadata:
  hermes:
    tags:
      - git
      - rebase
      - conflicts
      - divergence
      - recovery
    related_skills:
      - cpn-dev
      - cpn-delegate
      - cpn-async
      - cpn-merge
      - cpn-review
      - cpn-context
platforms:
  - linux
  - macos
  - windows
---

# Branch convergence

Bring a cloud-pi-native git repo back to pushable after its tree moves:
**rebase** the branch stack onto the moved `origin/main`, then resolve the
two states that block landing — **merge conflicts** and **divergent
commits**. Reusable standalone — any skill may call this loop directly, with
or without the rebase. Exit condition: `git status --porcelain` clean, no
duplicate commits in the log, push accepted.

## Org scope

This skill assumes the **cloud-pi-native** org only.

- Target repo: any `cloud-pi-native` repo — resolve it from the task or
  the checkout (`gh repo view --json nameWithOwner --jq .nameWithOwner`);
  `console` is the most-worked one. Artifact language (issues,
  discussions, PR bodies) is French; commit messages are English,
  conventional-commit, SSH-signed, with the
  `Co-authored-by: Automata <automata@shikanime.studio>` trailer.
- Push to `origin` only; PRs land on `main` through the merge queue
  (rebase) after one approving review and a green `Check jobs status`.
- PR↔issue linkage: `Refs #N`; never open a PR without an issue.
- Lifecycle: discussion → issue → issue comments → PR.

## When to Use

- Trunk moved (squash-landed PR, cascading rebase) and your stack must
  follow: "rebase and resolve the conflicts".
- "Rebase my branch stack onto main and fix the conflicts."
- `git rebase origin/main` stops on conflict markers.
- `git log --oneline origin/main..HEAD` shows the same change twice (same
  subject and patch on two commits) after a rebase, or `git push` is
  rejected non-fast-forward because the remote branch was rewritten.
- Another checkout rewrote a commit you also rewrote (stacked agents, two
  machines).

## Prerequisites

- git repo; the stack's branches exist (`git branch --list`).
- `git fetch origin` FIRST — rebasing onto a stale `origin/main` wastes
  resolution work, and remote rewrites only become visible after the fetch.

## Procedure 0 — rebase onto moved main

Skip the rebase when the branches already sit on the current `origin/main`;
Procedures A and B work on any tree state. The layout sweep in step 3
applies whenever an `origin/main` move relocated a directory, conflicts or
not.

1. Baseline.

   ```bash
   cd <local checkout>
   git fetch origin
   git branch --list && git log --oneline origin/main..HEAD -15
   ```

   Completion: branch set known; every stack commit visible.

2. Rebase bottom-up, one branch at a time.

   ```bash
   git rebase origin/main            # whole branch
   git rebase --onto origin/main <base> <branch>   # only the top of a stack
   ```

   The rebase stops at the first conflicted commit — resolve it (Procedure
   A), then `git rebase --continue`. Completion: rebase finishes with no
   skipped commits of yours.

3. Sweep the old layout when the `origin/main` move relocated a directory
   your PR also touches. Unconditional on conflicts: `origin/main` commits
   that ADD files under the old path merge cleanly, so no conflict appears
   even though files landed at the wrong place. Fix as a commit on the
   branch, then fold it into the owning commit with
   `git rebase -i <owning-commit>~1` (mark the fix `fixup`), or redo the
   move inside that commit with `git rebase -i` + `edit`.

## Procedure A — merge conflicts (mid-rebase)

1. Locate.

   ```bash
   git status --porcelain                 # UU/AA/DD paths = conflicted files
   git diff --name-only --diff-filter=U   # same list, files only
   ```

   Empty output = no conflicts; go to Procedure B.

2. Resolve, oldest commit first (the rebase is already bottom-up; resolve
   the current stop, `git rebase --continue`, repeat — resolving a parent
   re-materializes conflicts in its children, never trust an earlier scan).

   1. Read the conflict: git's standard `<<<<<<<` / `=======` / `>>>>>>>`
      markers. During a rebase the sides flip versus a merge: **`--ours`
      is the side you rebase ONTO (moved `origin/main`), `--theirs` is your
      commit.**

   2. Hand-merge (keep context, combine both intents, delete every marker
      line) or whole-side pick:

      ```bash
      git checkout --ours <file> && git add <file>    # moved origin/main side
      git checkout --theirs <file> && git add <file>  # your rebased change
      ```

   3. Port `origin/main`'s post-fork deltas when a whole-side pick drops
      them: files split, moved, or deleted on your side resolve at hunk
      level but silently discard `origin/main`'s newer semantics that lived
      in the dropped region — rotated keys, re-pinned IPs, new wiring,
      changed defaults. Enumerate per conflicted file with
      `git diff <fork-point>..origin/main -- <file>`, port each semantic
      delta by hand, then grep the resolved tree for the stale values.

   4. `git add <file> && git rebase --continue` (keep the commit message).
      `--skip` only when the commit became empty.

## Procedure B — divergent commits

1. Locate.

   ```bash
   git log --oneline origin/main..HEAD        # same subject/patch twice
   # or: git push rejected (non-fast-forward) after someone rewrote the branch
   ```

   A divergent change = one logical change present as two commits (your
   local rewrite and the remote rewrite).

2. Pick the surviving commit. Default = YOUR local rewrite (the remote one
   is usually a stale push or another agent's duplicate). Diff them first:

   ```bash
   git diff <remote-sha> <local-sha>
   ```

3. Converge — repoint the branch at the survivor and push safely. Both
   steps are required; leaving the branch on the loser keeps the divergence:

   ```bash
   git branch -f <branch> <survivor>
   git push origin <branch> --force-with-lease
   ```

   `--force-with-lease` (never bare `--force`) fails if anyone moved the
   branch since your fetch — exactly the guard you want.

4. Verify.

   ```bash
   git log --oneline origin/main..HEAD    # no duplicate subjects
   git push origin <branch> --force-with-lease   # accepted
   ```

## Push gate (all procedures)

```bash
git status --porcelain                       # clean
git log --oneline origin/main..HEAD          # no duplicate commits
git push origin <branch>                     # plain when fast-forward
# after a rewrite of the branch: git push origin <branch> --force-with-lease
```

A non-fast-forward rejection after a remote rewrite is expected — answer it
with `--force-with-lease`, not `--force`. Where the org's host setup
requires push-signing overrides, resolve the exact flags from the repo's
commit-signing config before pushing. After a successful push, prune
finished worktrees (`git worktree prune`) — a rewrite orphans the old
commits.

## Pitfalls

- **Non-fast-forward push after a remote rewrite.** `git push` rejects with
  `! [rejected] (non-fast-forward)` — that is the gate doing its job.
  Converge more (Procedure B), then push with `--force-with-lease`; never
  bare `--force` on a stack branch.
- **Stale origin/main.** Rebasing without `git fetch origin` rebases onto old
  `origin/main` — wasted resolution work.
- **Clean rebase ≠ correct tree.** Later commits replayed against
  hand-resolved earlier ones can silently revert a file to an older
  shape — the rebase succeeds against the wrong base and git flags no
  conflict, so the branch pushes and fails only at eval time. Audit the
  final tree against the pre-rebase head before pushing (see
  Verification). For Nix machines repos the concrete gate is the per-host
  eval sweep (`nix eval .#nixosConfigurations.<h>.config.system.build.toplevel.drvPath`
  — see `nixos-config-verification`); `nix-instantiate --parse` proves
  syntax only, never scope or option merges.
- **Shared worktrees.** Rebase in ONE worktree only — another worktree on
  the same branch goes stale mid-rebase (`git worktree list` to see them).
  Concurrent editors on the same branch: scope with
  `git rebase --onto origin/main <base> <branch>`, never rebase the same
  branch from two places.
- **Protected history.** Rebase only your own feature branch. `main`,
  release branches, and tags are protected — rewriting them is rejected at
  push. If a rebase looks like it drops commits from the middle of a stack,
  compare `git log --oneline origin/main..<branch>` before and after: a
  truncated range means the base was wrong; redo with
  `git rebase --onto origin/main <true-base> <branch>`.
- **Resurrection by reference.** After discarding a divergent commit,
  cherry-picking or merging the loser reintroduces it and re-diverges the
  branch. Pick the survivor, repoint the branch, and never reference the
  loser again.
- **Resolve at the rebase stop, not around it.** Hand-editing files in a
  detached HEAD or a scratch branch during a rebase forks parallel resolved
  copies when you later continue — resolve in the rebase's own stop
  (`git add` + `git rebase --continue`), or fold a fix into the owning
  commit afterwards with `git rebase -i <commit>~1` + `fixup`.
- **Whole-side picks flip during rebase.** `--ours`/`--theirs` mean the
  opposite of a merge: during `git rebase`, `--ours` is `origin/main`
  (the side you rebase onto) and `--theirs` is your commit. Check
  `git diff --name-only --diff-filter=U` and read the markers before
  picking a side.
- **tsc parity needs built workspace deps.** Diffing `tsc --noEmit` error sets
  against the old head is meaningless until workspace packages
  (`@cpn-console/shared`, `hooks`, …) are built: unbuilt deps resolve as
  TS2307 and silently suppress downstream errors, faking a cleaner baseline.
  Build them in BOTH trees before comparing; accept an error as pre-existing
  only after a counterfactual run on pristine origin/main shows it.

## Verification

```bash
git status --porcelain                        # empty
git log --oneline origin/main..HEAD           # no duplicate subjects
git push origin <branch> [--force-with-lease] # accepted
```

After a multi-commit rebase, audit the final tree, not just the conflict
state:

```bash
git diff <pre-rebase-head>..<new-head> --stat
```

## See also

- `cpn-context` — environment and harness facts, tool choice; read it
  first. When running under the Hermes harness, read `cpn-context`
  `references/hermes.md` for the harness primitives (execution ledger,
  board/kanban, delegation, CLI).
- `cpn-merge` — rewritten stack PRs land there; never force-push stack
  branches.
- `references/pr-resolve.md` — the GitHub plane (review threads, DoD
  ledger, red required checks, approvals): Gate 1 routes there and its
  Gate 3 drives this convergence loop back onto the PR.
- `cpn-dev` — landing gates; never force-push stack branches.
  mixes them.
- `cpn-delegate` — isolate before resolving when the main checkout is
  crowded; mandatory fresh-workspace isolation for every implementation
  unit.
- `cpn-async` — multi-link stacks whose streams each need this loop.

## Execution ledger

Track the work in the execution ledger: one entry per work item (gate, review
round, investigation phase, issue, or hypothesis check; one plain entry for a
single short action), marked complete only when the item's gate has passed and
the read-back confirms it, and marked skipped with a reason when the item does
not apply — the ledger is the execution record; status prose only reports
outcomes. When running under the Hermes harness, read `cpn-context`
for the ledger toolset.
