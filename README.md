# Skills

The agent skills catalog of the **cloud-pi-native** org, for
[Hermes](https://hermes-agent.nousresearch.com/docs) and compatible agents.

It carries two families:

- **`cpn-*`** — the console-specific skills, migrated from
  [`cloud-pi-native/console`](https://github.com/cloud-pi-native/console)
  (where they lived under `.agents/skills/`) into this dedicated catalog.
- **`sks-*`** — the org-neutral lifecycle workflows re-adapted from
  [`shikanime-labs/skills`](https://github.com/shikanime-labs/skills) for
  cloud-pi-native: each skill that ships a `references/cloud-pi-native.md`
  loads it as its org reference.

Both families cover the full lifecycle: **discussion → issue → issue
comments → PR**, with proven-done gates, French artifacts (issues,
discussions, PR bodies), conventional-commit English messages, signed
commits, and landing through the merge queue.

## Quick Start

### Install via npx skills (Claude Code, Codex, Cursor, OpenCode, …)

[skills.sh](https://skills.sh/) is the open agent skills registry. Install any
skill from this repo:

```bash
# List available skills
npx skills add cloud-pi-native/skills --list

# Install all skills globally (add -y to skip confirmation)
npx skills add cloud-pi-native/skills -g

# Install a specific skill
npx skills add cloud-pi-native/skills --skill cpn-dev -g
```

### Install as a Hermes skill source

```bash
hermes skills tap add cloud-pi-native/skills
hermes skills list
```

### Install via npm

```bash
npm install @cloud-pi-native/skills
npx agents export --target claude
```

The `agents` field in `package.json` and the `skills.json` manifest at the
repo root enable discovery by npm-based skill managers. Both list the skills
below.

## What's Here

Skills follow the [Agent Skills](https://agentskills.io/specification)
specification and live in five subdirectories named after the Hermes
built-in categories. The `path` fields in `skills.json` and `package.json`
point into them.

### Devops

Operates a running system: landing, release management, maintenance.

| Skill | Description |
| --- | --- |
| `cpn-merge` | Use when merging a reviewed PR in this repo: DoD ledger, threads, CI, and human approval gates, then land through the merge queue (rebase). |
| `cpn-pi-transition` | Use when auditing or moving GitHub Project issues between Product Increment iterations, reconciling PI and release milestones, or preparing an end-of-PI release review. |
| `cpn-release-notes` | Use when preparing, updating, or reviewing a human-readable dso-console release note for an RC or stable release. |
| `cpn-release-patch` | Use when cutting a patch hotfix in this repo: the milestone's merged PRs are the backport set, duplicated onto the base tag with plain git. |
| `sks-land` | Use when landing a target-org PR after reconciliation by sks-converge and review approval gates pass; closes the linked issue deliberately. |
| `sks-maintenance` | Use when maintaining the org's repos, fleet, and runtimes: renovate and language dependency bumps, nixpkgs/runtime upgrades, and the issue → PR → land → post-merge validation loop. |

### Software development

Operates on code: the authoring family, the local code loop, and the GitHub review loop (issue, PR, comment, discussion, triage).

| Skill | Description |
| --- | --- |
| `cpn-code-authoring` | Use when writing or reviewing domain code in cloud-pi-native/console: naming consensus, client-service verbs, layer discipline, fixture shape, migration parity for apps/backend and nginx routing. |
| `cpn-commit` | Use when committing in this repo: conventional commit shape enforced by commitlint. |
| `cpn-create-skill` | Use when creating, changing, evaluating, or standardizing a skill in cloud-pi-native/console, especially when its scope, Agent Skills structure, triggering, or comparative evidence must be defined. |
| `cpn-dev` | Use when contributing to this repo: issue-first lifecycle, workspace isolation, quality gates, PR workflow, or local Playwright E2E testing. |
| `cpn-discussion` | Use when opening, answering, converting, or closing a GitHub discussion in this repo: RFC framing, French prose, category by purpose, conversion to issue when converged. |
| `cpn-issue` | Use when drafting or revising issue titles and descriptions, opening, triaging, or closing an issue in this repo, including epics and their GitHub sub-issues. |
| `cpn-pr` | Use when drafting or revising pull request titles and descriptions, opening, updating or triaging a PR, rebasing its branch, or resolving pull request conflicts in this repo. |
| `cpn-project` | Use when boarding an issue or PR on the Socle project or setting its Status to the real phase: runtime resolution of the board and field ids, onboarding, transitions, drift audit. |
| `cpn-review` | Use when reviewing a PR or reconciling its review threads in this repo: ticket/Epic scope, documentation and downstream impact, French findings, DoD ledger, never merge. |
| `cpn-test` | Use when running or interpreting the console test stack — unit, e2e, migration validation or the SonarQube gate — before pushing or on red CI. |
| `cpn-triage` | Use when triaging issues or PRs in this repo, one item or the whole backlog: sweep untriaged items, fill every empty derivable field, and requalify items whose evidence moved after triage. |
| `sks-commit` | Use when committing in a target-org repo: plain-English imperative titles and repo-enforced hooks such as gitlint or DCO win. |
| `sks-converge` | Use when a jj stack needs restacking onto moved main, conflicts or divergent changes block the repo, or a PR's review threads, DoD ledger, and red required checks need reconciliation before landing. |
| `sks-dev` | Use when running the local dev loop in a target org's repos: branching in a fresh jj workspace, push-to-origin, jj bookmark tracking, and landing via plain gh pr merge or direct push. |
| `sks-discussion` | Use when opening an RFC Discussion in the target org as the pre-issue stage: converge on the problem, then derive the issue. |
| `sks-issue` | Use when opening an issue in an org repo: body is the problem statement, acceptance criteria as a command-decidable tasklist; owns the create → triage order. |
| `sks-issue-refine` | Use when iterating a problem to convergence inside its GitHub issue via research and comments before deriving the PR. |
| `sks-milestone` | Use when provisioning, assigning or auditing GitHub milestones: milestone shape and title convention, release planes per org, drift audit, rename backfill. |
| `sks-pr` | Use when opening a PR in a target-org repo: push to origin, bare --head, plain-English title, issue linkage, isolation gate, opens as a draft. |
| `sks-project` | Use when tracking issue/PR advancement on an org board: resolve the board from context or provision one, set Status to the real phase, audit drift. |
| `sks-review` | Use when reviewing code, a diff, a PR, or an issue — including unattended org-repo reviews: route by surface to the PR, issue, nixpkgs, NixOS-module, or catalog-skill topic. |
| `sks-triage` | Use when triaging org issues, PRs, discussions, or notification queues: sweep a repo or org, assign empty context-derivable fields, close unworkable items, requalify when evidence moved. |

### Security

Audit surfaces around the sks-audit umbrella.

| Skill | Description |
| --- | --- |
| `sks-audit` | Use when auditing fleet or org health: security alerts, redteam, CI failures, alerting, Flux readiness, k8s events, SDLC efficiency, source-code audits — dedup, file findings, fastlane fixes. |

### Productivity

Operates on information about work: planning, board loops, reporting, context, docs, wiki.

| Skill | Description |
| --- | --- |
| `cpn-docs` | Use when editing cloud-pi-native docs repos or authoring ADRs. |
| `cpn-iterate` | Use when running a board-driven work loop across cards: pull the next card, run the unit lifecycle, stop on empty active column, BLOCKED parking, or exhausted budget. |
| `cpn-plan` | Use when planning a milestone from a goal: converge the direction, decompose into dependency-ordered units, fill the milestone with triaged, boarded issues and delivery dependencies. |
| `cpn-wiki` | Use when editing the repository wiki: Home stays the index, one owner per page, direct push without PR, clone the .wiki.git remote first. |
| `sks-context` | Use when working in a target org's repos or operating the agent harness (Hermes or Mistral Vibe, AutoClaw, dsh): the ecosystem map, environment facts, and harness references. |

### Autonomous AI agents

Agent orchestration and substrate: workspaces, fan-out, swarm, identity switching.

| Skill | Description |
| --- | --- |
| `cpn-delegate` | Use when isolating one unit of work in a fresh git worktree — the default working surface for every implementation unit. |
| `sks-async` | Use when splitting multi-unit work into parallel, isolated jj workspaces (depth-tree fan-out) and landing as independent plain `gh pr` merges. |
| `sks-delegate` | Use when isolating one unit of work in a fresh jj workspace — the mandatory entry to implementation for every unit, so concurrent WIP never folds in and bookmarks/pushes stay scoped. |
| `sks-swarm` | Use when distributing a task across a cluster of agents over A2A — route by capability need, machine resource, and runner pressure, optionally in a disposable sks-adversarial sandbox. |

## Development

Validate the catalog (manifests, frontmatter, no stale `.agents/skills`
paths) before committing:

```bash
python3 scripts/check-catalog.py
```

The same check runs in CI on every pull request.

### Evals

Every skill carries `evals/evals.json` — realistic prompts plus assertions, in
the agentskills.io test-case format. Commit `evals/evals.json` alongside any
skill change.

### Adding a skill

See [AGENTS.md](AGENTS.md): create `skills/<category>/<name>/SKILL.md` with
valid frontmatter, add the skill to the catalog tables above and to both
manifests (`skills.json`, `package.json` `agents.skills`), and commit.

## License

Apache-2.0 — see [LICENSE](LICENSE).
