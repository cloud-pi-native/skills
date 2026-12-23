---
name: cpn-commit
description:
  "Use when committing in this repo: conventional commit shape enforced by
  commitlint."
license: Apache-2.0
metadata:
  version: 1.2.2
---

# Commits

The `commit-msg` Husky hook runs commitlint (`commitlint.config.cjs`, extends
`@commitlint/config-conventional` with `'body-leading-blank': [2, 'always']`).
Release Please derives version bumps from the type.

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

## Prerequisites

- Feature branch off `origin/main`, `git branch --show-current` to confirm —
  never commit on `main`.
- Husky hooks active via `pnpm install`; commitlint rejects a malformed
  message at `commit-msg`.

An unmet requirement is a reported blocker, never a silent scope change.
Never bypass hooks with `--no-verify`.

## Commit shape

| Rule     | Value                                                                                     |
| -------- | ----------------------------------------------------------------------------------------- |
| Types    | `feat`, `fix`, `chore`, `docs`, `refactor`, `revert`, `build`, `feature`                  |
| Scope    | optional, `type(scope):`                                                                  |
| Breaking | `type!:` / `type(scope)!:`                                                                |
| Subject  | imperative, lowercase start, no trailing period                                           |
| Body     | optional, separated from the subject by exactly one blank line                            |
| Footer   | `Refs #N`; never `Closes #N` — issues close deliberately after verification               |

Reference safety: a bare `#N` resolves to an issue/PR on the target repo.
Cross-repo references use a full URL or `owner/repo#N`.

Keep the subject ≤ 72 chars — GitHub truncates `messageHeadline` at 72
bytes with `…`, breaking downstream title-parity checks.

## Merge-time messages

Repos land through the merge queue as a REBASE merge (`cpn-merge`) —
your commits land as-is; there is no merge-time message to craft. Subject
quality is a commit-time concern (commitlint enforces it). `-m` on
`gh pr merge` is the `--merge` strategy boolean, never a message flag.

## Procedure

Single-line message:

```bash
git commit -m "fix: prevent null group lookup in keycloak sync"
```

With a body, use a heredoc; repeated `-m` flags are fragile under shell
quoting. The blank line after the subject satisfies `body-leading-blank`:

```bash
git commit -m "$(cat <<'EOF'
feat(plugins): add vault secret rotation

Supports monthly rotation via the hook post step.

Refs #123
EOF
)"
```

Fold work into the last commit with `git commit --amend` — never amend a
commit that is already pushed and under review.

## Verify

`git log -1 --format=%B` — shape matches the table; footer `Refs #N` present
when an issue stands behind the commit.
