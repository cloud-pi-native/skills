---
name: cpn-context
description:
  "Use when working in a cloud-pi-native's repos or operating the agent harness
  (any harness — Hermes, Mistral Vibe, AutoClaw, dsh): the ecosystem map, environment
  facts, and harness references."
version: 0.3.5
author: Automata
license: Apache-2.0
metadata:
  hermes:
    tags:
      - environment
      - conventions
      - catalog
      - harness
    related_skills:
      - cpn-dev
      - cpn-delegate
      - cpn-commit
      - cpn-merge
      - cpn-pr
platforms:
  - linux
  - macos
  - windows
---

# Skills Context

The shared context for the workflow skill family: one doctrine, the
environment assumptions every skill builds on, how the family fits
together, and the harness surfaces behind
`references/`. Every sibling skill assumes this model; read it before
working in any cloud-pi-native repo, and when sibling skills seem to conflict
with each other.

## When to Use

- Starting work in any cloud-pi-native repo, before picking a workflow skill.
- Unsure which sibling skill owns a concern — the family table routes it.
- Sibling skills appear to conflict — this doctrine arbitrates.
- The user asks anything about the harness in use, even by indirect name
  ("this tool", "you") — how it is configured, where a setting or file
  lives, or why the agent did or did not act.
- A task needs this catalog installed into the harness, or the harness's
  operation explained — the matching reference below carries the detail.

## One doctrine

The lifecycle is **discussion → issue → issue comments → PR**:

- The issue body is the problem statement; acceptance criteria are a
  command-decidable tasklist — the gate ledger.
- Issue comments carry findings and evidence; the PR proves the ledger
  N-of-N.
- The PR↔issue link is Development metadata added at triage, never a body
  line.
- Landing is `gh pr merge --squash` for a lone PR; a native stack lands
  top-first with `gh stack merge` (`cpn-merge`). A direct push to `main`
  needs explicit user authorization.

The working stance behind every unit: prefer the long-term solution, fix the
root cause, never land a tactical patch that accrues debt. There is no hard
SLA — correctness and durability outrank turnaround time, so take the time to
do it properly.

Coherence is the standing constraint behind that stance, decoherence
its failure mode: a system decoheres as locally-valid but mutually
incompatible models accrete,
until the cost of change is dominated by translating among them. Two
forces drive it — change rate and un-finished transitions — so a unit
that re-models what an owning skill already models is refused here and
routed to its owner; an overlapping skill is folded into its owner or
split to file-disjoint siblings, never shipped as a parallel dialect.

Skill bodies assume the cloud-pi-native org; the org environment facts are
inlined in the Org environment section below. Org-wide working conventions
(scope, artifact language, doctrine): `references/org-scope.md` — read both
first.

## Org environment

- Org identity: `cloud-pi-native`. Target repo: any `cloud-pi-native` repo —
  resolve it from the task or the checkout (`gh repo view --json
  nameWithOwner --jq .nameWithOwner`); `console` is the most-worked one.
  Artifact language for user-facing text (issues, discussions, PRs) is
  French; commits are English.
- Effective permissions: `yorha-operator` holds `pull` only on cpn repos —
  `.permissions.triage: false` and `.permissions.push: false`.
  No push, no issue-metadata writes; milestone creation returns 404
  without the triage right (reported during the console#3203 template
  migration). PRs are authored under `shikanime`; metadata writes go to a
  human with triage.
- Org issue fields: `orgs/cloud-pi-native/issue-fields` returns 404 — a
  valid "absent for this viewer" state, not a parse error. The REST
  endpoint 404s for non-admin members even where fields exist; resolve
  known field ids live via `gh api`.
- Org projects: `gh project list` returns nothing under this token. The
  `Socle` board (project 2) exists but board state is identity-scoped —
  card existence and Status read only under the rights-holding
  `shikanime` identity.
- Discussions: `cloud-pi-native/.github` has `has_discussions: false` —
  no org-level RFC surface; RFCs live in `console` Discussions
  (General / Ideas), with `cpn-discussion` owning the surface.
- cloud-pi-native mirrors (e.g. `cloud-pi-native-console`) are a separate
  case — probe per repo, never infer rights from the org
  (`cpn-triage` → `references/write-permissions.md`).

## Board substrate

The board is the live execution state of the workflow — not an optional
add-on. The three surfaces keep distinct roles:

- The **issue** is the external contract: problem statement plus
  command-decidable acceptance criteria.
- The **board card** is the live execution state: cards move
  `ready → running → done/blocked`; the dispatcher claims ready cards and
  spawns the assigned profile in an isolated workspace.
- The **PR** is the artifact; the card's metadata carries the evidence
  (changed files, findings, verification output).

A card is created when a unit becomes executable — by `cpn-plan` when a
unit is scheduled, by `cpn-iterate` when work is picked up — wired to its
dependencies and closed only on verified evidence with the harness board
primitives; `references/harness.md` routes the board surface to the
mapping file of the harness in use. One card per unit of work: the card
references the issue, it never restates it — no duplicate ledgers.

Delegation vs cards: delegated children are in-process — same session,
results return to the parent directly, and the fan-out dies with the
session. Cards are out-of-process — the dispatcher spawns the assignee in
an isolated workspace, state survives restarts, and joins are scheduled
by auto-promotion instead of by a waiting parent. Delegate when the unit
fits inside the current work and the parent will verify and fold in the
result itself; card it when the unit must outlive the session, needs an
audit trail, belongs to a different profile, or the join must survive the
parent crashing. The two compose: a delegated parent may mirror its tree
to cards (see `cpn-async`).

A child self-report is never proof: verify the artifact before the card
moves to done. When the harness has no board, degrade gracefully to the
existing issue/execution ledger — the doctrine holds, the board is simply
implicit.

## Coherence gate

Before any new skill, module or doc, run this gate:

1. What existing model owns this concern? None owns it: proceed.
2. An owner exists: count the translation surface the proposal adds;
   a new dialect of an owned model is refused even on explicit human
   request — state the refusal, offer the fold (extend the owner) or
   the split (file-disjoint sibling), and log it in the issue.
3. Sweet Spot bound: tolerate at most a few dominant paradigms plus
   jitter; a proposal adding a paradigm past that bound needs an
   ADR-style justification in the unit itself.

## Environment assumptions

Every family skill assumes, without restating:

- Work runs as an agent account with org membership. Probe before work:
  `gh api user --jq .login` and
  `gh api repos/cloud-pi-native/<repo> --jq '{push: .permissions.push, triage: .permissions.triage}'`.
  `triage: false` rejects every issue-metadata write class (each with a
  different misleading error) — delegate the writes to the identity with
  rights on cloud-pi-native repos) and report a blocked sweep, never a
  field-by-field retry; `cpn-triage` → `references/write-permissions.md`
  is the canonical home for the probe and its false case.
- Org-wide sweeps skip archived and empty repos. Enumerate with
  `gh repo list cloud-pi-native --json name,isArchived,defaultBranchRef`,
  and intersect `search/issues?q=org:` counts with that filtered set — the
  search API has no archived filter and counts archived repos.
- Trunk is `origin/main` and may be protected by rulesets — the classic
  branch-protection endpoint reads ruleset-backed repos as unprotected.
- Every implementation unit runs in a fresh git worktree pinned to
  `origin/main`; the cloned checkout is a read-only reference surface.
- A push that must run as a given `gh` account goes through
  `scripts/push.py`: one commit as a branch, pushed without force, the
  remote head read back, and the starting account restored on every exit
  path. `cpn-pr` owns the pull request step around it.
- Commits carry a plain-English imperative title, the org co-author
  trailer, and any repo-mandated sign-off; `cpn-commit` owns the shape.
- Every change linked to an issue moves the issue's planning status via
  `setIssueStatus` (per-repo ids from `repository.planningStatuses`), read
  back after the write — mechanism in `cpn-triage/references/close.md`,
  lifecycle mapping in `cpn-dev`. A change that leaves the linked issue's
  status unmoved is an incomplete change; the issue list must never lag the
  PR behind it.
- Claims — pushed, landed, merged — are proven against real command output
  before reporting; success lines prove nothing.
- Unmet assumptions surface as
  `BLOCKED: <requirement> — <evidence> — <recovery>`,
  never as a silent scope change.
- The account's hourly GraphQL budget is shared with the fleet's cron jobs, so
  `gh` writes can fail mid-flow while plain REST keeps working: read
  `references/gh-api-budget.md` when any `gh` call reports a rate limit.

## Harness surfaces

Skill bodies stay harness-neutral. The generic primitive interface —
the six surfaces every harness maps — lives in `references/harness.md`;
read it whenever a body names a primitive (skill surface, ledger, board,
delegation, scheduler, operator surface). Each harness's concrete
mapping loads on demand:

- When running under the Hermes harness, read `references/hermes.md` for
  the execution-ledger toolset, the board primitives, and the media and
  screen surface.
- When running under Mistral Vibe, read `references/vibe.md` for skill
  discovery, the config and env surface, Desktop-vs-CLI differences,
  plugins, and this catalog's resync routes.
- When running under AutoClaw, read `references/autoclaw.md` for the
  skills directory, the goals ledger, the team sessions board, the job
  scheduler, and the config file surface.
- When running under dsh (the DeepSeek harness), read
  `references/dsh.md` for the profiles and sessions layout, the ledger
  toolset, and the plugin surface.

The mapping table in `references/harness.md` routes each primitive to
its mapping file. Catalog resync on the harness side is the catalog resync
pass; the per-harness routes live in the mapping files
(`references/hermes.md`, `references/vibe.md`, …).

## How the family fits

| Concern | Skill |
| --- | --- |
| Pre-issue convergence | `cpn-discussion` |
| Issues and the gate ledger | `cpn-issue`, `cpn-issue-refine`, `cpn-triage` |
| Isolation for every unit | `cpn-delegate` |
| Commits | `cpn-commit` |
| Review | `cpn-review` |
| PRs | `cpn-pr`, `cpn-pr`, `cpn-triage` |
| Landing | `cpn-merge` |
| Fan-out and swarm | `cpn-async`, `cpn-swarm` |
| Board state | `cpn-project` |
| Live execution state | harness board primitives (see "Board substrate") |
| End-of-loop block | a status block |

The coordination ladder is one-way and takes the minimum rung that fits:
`cpn-delegate` — one unit; `cpn-async` — N parallel units, one repo;
`cpn-swarm` — units needing different machines or capabilities.

## Procedure

1. Read the Org environment section above (this catalog assumes the
   cloud-pi-native org). When running under a harness, also
   read its mapping file — `references/hermes.md`, `references/vibe.md`,
   `references/autoclaw.md`, or `references/dsh.md` — routed by
   `references/harness.md`.
2. Run the assumption probes above before any unit; report unmet ones as
   blockers.
3. Route the work through the family table; when a sibling skill's
   instructions contradict this doctrine, the doctrine wins and the
   conflict is filed as an upstream issue.

## Pitfalls

- Treating an unprobed assumption as true: an expired gh token or missing
  push right invalidates every downstream step, so probe first.
- Inventing org facts the skill does not carry; probe the live repo
  instead and update the inlined org facts with what the probes return.

## Verification

```bash
gh api user --jq .login
gh api repos/cloud-pi-native/<repo> --jq '{push: .permissions.push, triage: .permissions.triage}'
test -d .git && git log -1 --format=%h origin/main
```

## See also

- `cpn-dev` — the full dev loop this context underpins.
- `cpn-delegate` — the isolation entry every unit passes through.
- `cpn-commit` / `cpn-merge` — the commit and landing shapes.

## Execution ledger

Track the work in the execution ledger: one entry per work item (gate, review
round, investigation phase, issue, or hypothesis check; one plain entry for a
single short action), marked complete only when the item's gate has passed and
the read-back confirms it, and marked skipped with a reason when the item does
not apply — the ledger is the execution record; status prose only reports
outcomes. Read `references/harness.md` for the primitive interface; the
mapping file of the harness in use carries the ledger toolset.
