---
name: cpn-delegate
description:
  "Use when isolating one unit of work in a fresh git worktree — the default
  working surface for every implementation unit."
license: Apache-2.0
metadata:
  version: 1.0.2
---

# Work isolation

One unit of work = one worktree off `origin/main`. A checkout holding
unrelated work in progress is never the editing surface.

Resolve the target repo from the task or the checkout, e.g.
`gh repo view --json nameWithOwner --jq .nameWithOwner`; worktrees are
named `<repo>.<topic>`.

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

## Procedure

1. Open the worktree off the remote tip — a sibling of the repo root, never
   inside it:

```bash
git worktree add ../<repo>.<topic> -b <branch> origin/main
cd ../<repo>.<topic>
```

- `<branch>` = `<type>/<slug>`, prefix matching the commit type
  (`feat/vault-rotation`, `docs/repo-skills`).
- Pin `origin/main`, never local `main` (stale).
- `pnpm install` in the worktree: Husky hooks and deps are per-worktree.

2. Implement, commit per `cpn-commit` — one logical change.

3. Run the isolation gate before any push: `git status --porcelain
   --untracked-files=all` is empty and `git diff --stat origin/main...HEAD`
   names only this unit's files. A stray file stops the push. Then push
   and hand off to `cpn-pr` (draft, French body, issue linked):

```bash
git push -u origin <branch>
```

## After landing

From the original repo root:

```bash
git worktree remove ../<repo>.<topic>
git branch -d <branch>
git fetch --prune
```

## Pitfalls

- `rm -rf` on a worktree holding uncommitted work — WIP loss;
  `git worktree remove` refuses unless clean.
- Basing on local `main` — rebase onto `origin/main` before pushing
  (`cpn-pr`).
- Two units in one worktree — out-of-scope fixes become follow-up issues
  (`cpn-dev`).

## Verify

```bash
git worktree list
git status --porcelain # clean before switching units
```

## See also

`cpn-dev` (lifecycle, quality gates) · `cpn-commit` · `cpn-pr` ·
`cpn-merge` (landing, cleanup).
