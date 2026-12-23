---
name: cpn-doc
description:
  "Use when documenting a cloud-pi-native project: canonical docs/ and documentation repos (fiches, ADRs) under PR, and the repo wiki as index (enable it, keep Home.md current, direct push)."
license: Apache-2.0
metadata:
  version: 0.1.1
---

# Project Documentation

Maintain a cloud-pi-native project's technical documentation on two coupled
surfaces. Canonical content — in-repo `docs/` and the two documentation
repos — is versioned and PR-reviewed. The GitHub wiki is a rendered human
index that links to it.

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

- "Write or update the canonical `docs/` page for <repo>."
- "Add a fiche or an ADR to a cloud-pi-native documentation repo."
- "Set up / enable the wiki for <repo>."
- "Add a page to <repo>'s wiki, or backfill technical documentation into it."

Don't use for: content that needs review — the wiki bypasses branch
protection, so org-sensitive or secret-adjacent material always stays in
the repo under PR.

## Doctrine

1. **Canonical first, under PR.** Detail lives in the target repo's `docs/`
   or in `cloud-pi-native/documentation` /
   `cloud-pi-native/documentation-interne-socle` — read
   `references/documentation-repos.md` for those repos' mechanics
   (content branches, fiche/ADR authoring, landing gates). The wiki links
   outward; link, never fork the same fact into both surfaces.
2. **One UI-only gate.** The wiki flag is API-settable
   (`gh repo edit --enable-wiki`), but the FIRST page can only be created
   in the web UI — no REST/GraphQL/CLI endpoint covers page creation, and
   the `.wiki.git` remote does not exist until a page exists. Do it once
   by hand (CDP recipe: `references/wiki-home-cdp.md`), record it as a
   manual step, then every later change is a plain push.
3. **No PR review on wiki content.** Wiki pushes bypass branch protection
   entirely — the accepted trade-off for rendered, searchable pages.
4. **`Home.md` is the index.** Update it on every page add, move, or
   rename, in the same commit — an unlisted page is unreachable.
5. **One owner per page.** Head each page with the owner comment; unowned
   pages rot. Relative Markdown links only between wiki pages.
6. **Language and branch.** French prose, English identifiers and
   commands. The wiki remote's branch is `master`, not `main`.

## Procedure

1. **Scope the target repo.** Work targets `cloud-pi-native/*` only — see
   Org scope. Probe the wiki flag: `gh api repos/OWNER/REPO --jq .has_wiki`.
2. **Enable the wiki (API).** `gh repo edit OWNER/REPO --enable-wiki` when
   false, then re-probe — verify `true`.
3. **Create the first page (UI-only, once).** Open
   `https://github.com/OWNER/REPO/wiki` and create `Home` with a one-line
   index, or drive it from the shell with `references/wiki-home-cdp.md`.
   Skip if the wiki already renders.
4. **Write the canonical content first.** Author the detail in `docs/` or
   the documentation repos under a normal PR (issue → PR → review →
   land); keep each wiki page to a summary that links to it. Move
   wiki-resident detail into `docs/` in the same PR and leave a linking
   stub — never keep two copies.
5. **Seed or sync wiki pages (normal git from here).**

   ```bash
   git clone git@github.com:OWNER/REPO.wiki.git && cd REPO.wiki.git
   # pages are *.md at the repo root; Home.md is the index
   $EDITOR Home.md Page.md
   git add . && git commit -m "docs: add <page>" && git push origin master
   ```

   Pull before every edit cycle — the web UI and git writes share one
   history. Head each page:
   `<!-- owner: <team-or-login> | purpose: <one line> -->`. Backfilling a
   full docset: write every index page locally first, land them in ONE
   commit.
6. **Verify.**

   ```bash
   gh api repos/OWNER/REPO --jq .has_wiki     # true
   git ls-remote git@github.com:OWNER/REPO.wiki.git HEAD
   # open https://github.com/OWNER/REPO/wiki — Home renders and lists pages
   ```

## Pitfalls

- **Page-creation API does not exist.** REST `repos/.../wiki/pages` 404s,
  GraphQL has no wiki mutations; the `.wiki.git` remote 404s until the
  first UI page exists — do not retry the clone before then.
- **Wiki pushes bypass review.** No ruleset, no branch protection, no PR.
- **Stale clone.** Pull before every edit cycle; pushing a stale local
  clone after web-UI edits loses writes.
- **Stale `Home` index** — a page missing from `Home.md` is unreachable.
- **Unowned pages** — add the owner/purpose comment or the page rots.
- **Duplicating canonical `docs/`** — link it from wiki pages, never fork.
- **Wrong branch** — the wiki remote is `master`, not `main`.

## See also

- `cpn-context` — environment and harness facts; read it first.
- `cpn-dev`, `cpn-commit`, `cpn-pr` — the change loop (issue → PR →
  land); wiki changes skip it by design.
- `references/documentation-repos.md` — when authoring in the two
  documentation repos (fiches, ADRs, landing gates, git pitfalls).
- `references/wiki-home-cdp.md` — when the first wiki page must be
  created from the shell (CDP drive of the web-UI-only step).
