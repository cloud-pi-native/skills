---
name: cpn-edit
description:
  "Use when a write-phase change needs authoring conventions: match edited
  files to a topic in the index and load its reference (TS, console domain
  code, k8s/helm, prose, GitHub text, skills)."
version: 1.0.0
author: Automata
license: Apache-2.0
metadata:
  hermes:
    tags:
      - editing
      - authoring
      - conventions
      - identification
    related_skills:
      - cpn-dev
platforms:
  - linux
  - macos
  - windows
---

# Authoring umbrella (cpn-edit)

`cpn-edit` is a knowledge-base skill: this body carries the routing
index, and each authoring surface lives in one topic file under
`references/`. Match the files being edited to the table below, load
the matched topic file, and apply its rules. If several rows match,
prefer the most specific.

Verify a topic per `cpn-review` conventions before shipping a topic change.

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

## Identify the authoring topic (match table)

| File / trigger | Topic file |
| --- | --- |
| `.ts` / `.tsx` under `apps/` or `packages/` (console client/backend/shared) | `references/ts.md` |
| Console domain code — `apps/backend/**`, `packages/shared/**`, strangler-fig parity | `references/console-code.md` |
| New skill / profile under `skills/` | `references/skill.md` |
| `.py` under `skills/` — a script or an eval runner | `references/skill.md` |
| Kubernetes manifests, `kustomization.yaml`, overlays, `Deployment` / `STS` | `references/kubernetes-manifests.md` |
| Docs, runbooks, commit / PR / issue body (STE prose), error messages | `references/text.md` |
| GitHub issue / PR / comment body, review threads | `references/github-text.md` |
| Markdown files in `skills/`, `docs/`, READMEs (80-column wrap, no parentheses, `per`/`see` cross-references) | `references/markdown-prose.md` |

Do not double-apply: console domain code (`apps/backend`, `packages/shared`) routes to `references/console-code.md`; deployment manifests and helm charts route to `references/kubernetes-manifests.md` — one file, one topic. One markdown file takes two layers, not two
topics: `references/markdown-prose.md` owns the mechanics (wrap, parentheses,
cross-reference shorthand) and `references/text.md` owns the sentence content.

## Shared references

The comment bar, prose caps, org map, and family entry points all live in
the prose topic: `references/text.md`. Topic files point at them from there.

## See also

- `cpn-context` — environment and harness facts, tool choice; read it
  first. When running under the Hermes harness, read `cpn-context`
  `references/hermes.md` for the harness primitives (execution ledger,
  board/kanban, delegation, CLI).
`cpn-dev` (dev loop write phase), `cpn-commit`, `cpn-pr`, `cpn-context`.

## Verification

No standalone command: each topic file carries its own verification
block; this skill only routes to it.

## evals routing

`evals/evals.json` carries the routing evals: three identification-routing matches
(two trigger phrasings plus one variant), one no-double-apply edge case, and
one anatomy check. Run with the repository's eval harness; assertions check
scope routing, not trivia.

## Execution ledger

Track the work in the execution ledger: one entry per work item (gate, review
round, investigation phase, issue, or hypothesis check; one plain entry for a
single short action), marked complete only when the item's gate has passed and
the read-back confirms it, and marked skipped with a reason when the item does
not apply — the ledger is the execution record; status prose only reports
outcomes. When running under the Hermes harness, read `cpn-context`
for the ledger toolset.
