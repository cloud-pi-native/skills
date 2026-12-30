---
name: cpn-delegate
description: >-
  Use when isolating a unit of work in a git worktree, or splitting work into
  parallel units for several agents: one worktree, branch and PR per unit.
license: Apache-2.0
metadata:
  version: 2.0.0
---

# Work isolation and fan-out

One unit of work = one worktree off `origin/main`, one branch, one PR. A
checkout holding unrelated work in progress is never the editing surface.

Take the smallest shape that fits:

| Work | Shape |
| --- | --- |
| One unit | One worktree, no child agent |
| Several independent units in one repo | One worktree and one child agent per unit: read `references/fan-out.md` |
| Many read-only measurements | Child agents without worktrees: `references/fan-out.md`, Measurement |
| Units that need another machine or model | A2A dispatch: read `references/a2a.md` |

If the harness already opened the session in a fresh worktree or a cloud
clone, use it. Do not nest a second one.

## Procedure

1. Open the worktree off the remote tip — a sibling of the repo root, never
   inside it:

```bash
git fetch origin
git worktree add ../<repo>.<topic> -b <branch> origin/main
cd ../<repo>.<topic>
```

- `<branch>` = `<type>/<slug>`, prefix matching the commit type
  (`feat/vault-rotation`, `docs/repo-skills`).
- Name `origin/main` explicitly: without it, git starts from the current
  `HEAD`.
- Install dependencies in the worktree (`pnpm install` in `console`): hooks
  and `node_modules` are per worktree.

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

The queue rewrites commits (rebase or squash), so they have new SHAs and
`git branch -d` can refuse the branch as unmerged. Use `-D` only once the PR
reads `MERGED`.

## Pitfalls

- `rm -rf` on a worktree holding uncommitted work — WIP loss;
  `git worktree remove` refuses unless clean.
- Two units in one worktree — out-of-scope fixes become follow-up issues
  (`cpn-dev`).
- One branch checked out in two worktrees — git refuses it; branches are
  shared by every worktree of the repo.

## See also

`cpn-dev` (lifecycle, quality gates) · `cpn-commit` · `cpn-pr` ·
`cpn-merge` (merge handover).

- `cpn-context` `references/cloud-pi-native.md` — org rules (language, commits,
  landing, access); read once per session.
