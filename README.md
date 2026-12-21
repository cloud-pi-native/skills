# Skills

The agent skills catalog of the **cloud-pi-native** org, for any
[Agent Skills](https://agentskills.io)-compatible agent (Hermes, Mistral
Vibe, Claude Code, Codex, …).

Every skill carries the **`cpn-*`** prefix and this catalog assumes the
**cloud-pi-native** org only: skills target `cloud-pi-native` repos (default
`cloud-pi-native/console`) and never branch on another org. The console
skills were migrated from
[`cloud-pi-native/console`](https://github.com/cloud-pi-native/console)
(where they lived under `.agents/skills/`), and the console-relevant
lifecycle workflows were re-adapted here under `cpn-*` names.

The catalog covers the full lifecycle, with proven-done gates, French
artifacts (issues, discussions, PR bodies), conventional-commit English
messages, signed commits, and landing through the merge queue.

## The lifecycle

```mermaid
flowchart LR
  CTX[cpn-context] --> PLAN[cpn-plan / cpn-milestone]
  PLAN --> DISC[cpn-discussion]
  DISC --> TRI[cpn-triage]
  TRI --> ISS[cpn-issue / cpn-issue-refine]
  ISS --> BOARD[cpn-project / cpn-iterate]
  BOARD --> W[cpn-delegate]
  W --> DEV[cpn-dev / cpn-edit / cpn-commit / cpn-test]
  DEV --> PR[cpn-pr]
  PR --> REV[cpn-review / cpn-converge]
  REV --> MERGE[cpn-merge]
  MERGE --> REL[cpn-release-notes / cpn-release-patch / cpn-pi-transition]
  MERGE --> DOCS[cpn-doc]
```

| Stage | Skills | What happens |
| --- | --- | --- |
| Context | `cpn-context` | Org and harness facts before any work: accounts, board, toolchain. |
| Plan | `cpn-plan`, `cpn-milestone` | Converge the direction, decompose into dependency-ordered units, fill the milestone; milestone/release-plane mechanics. |
| Discuss | `cpn-discussion` | RFC discussion as the pre-issue stage when the problem is unconverged. |
| Triage | `cpn-triage` | Sweep the backlog/notifications: fields, labels, clustering into épics/sub-issues. |
| Issue | `cpn-issue`, `cpn-issue-refine` | French problem statement + command-decidable acceptance tasklist; iterate the issue to convergence. |
| Board | `cpn-project`, `cpn-iterate` | Card on the Socle project, Status moved to the real phase; the loop pulls the next card. |
| Isolate | `cpn-delegate` | One fresh worktree per unit so concurrent WIP never folds in. |
| Implement | `cpn-dev`, `cpn-edit`, `cpn-commit`, `cpn-test` | Local loop, authoring conventions, conventional commits, unit/e2e test stack. |
| Open PR | `cpn-pr` | Draft with `Refs #N`, isolation gate, duplicate/stack check. |
| Review | `cpn-review`, `cpn-converge` | PR verdict against ticket/Epic/docs impact; rebase and reconcile threads on moved main. |
| Land | `cpn-merge` | DoD ledger, CI, human approval, merge queue (rebase). |
| Release | `cpn-release-notes`, `cpn-release-patch`, `cpn-pi-transition` | RC/stable notes, hotfix backports, PI iteration moves. |
| Document | `cpn-doc` | Docs repos, ADRs, and the wiki index. |

Continuous org operations run alongside the loop: `cpn-audit` (fleet/org
health), `cpn-maintenance` (renovate/runtime bumps), and `cpn-async` /
`cpn-swarm` for parallel fan-out of multi-unit work.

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

### Install as a skill source in a specific harness (optional)

Harnesses with their own registry read this repo directly — e.g. Hermes:

```bash
hermes skills tap add cloud-pi-native/skills
hermes skills list
```

Other harnesses: use `npx skills` above or clone the repo below.

### Install by cloning the repo

The package is not published to npm — install from the repo itself:

```bash
git clone https://github.com/cloud-pi-native/skills.git
# copy the skills you need into your agent's skill directory, e.g.
cp -r skills/software-development/cpn-dev ~/.claude/skills/cpn-dev
# any agent skills dir works: ~/.agents/skills, ~/.hermes/skills, …
```

The `skills.json` manifest at the repo root lists every skill with its path
and description; `package.json` carries the same list in its `agents.skills`
field for tooling that reads the repo directly.

## What's Here

Skills follow the [Agent Skills](https://agentskills.io/specification)
specification and live in five category subdirectories: `devops`,
`software-development`, `security`, `productivity`,
`autonomous-ai-agents`. The `path` fields in `skills.json` and `package.json`
point into them.

### Devops

Operates a running system: landing, release management, maintenance, and the socle component upgrade runbooks (GitLab, Keycloak, SonarQube).

| Skill | Description |
| --- | --- |
| `cpn-gitlab-19-upgrade` | Use when moving a socle GitLab from 18.11 to 19.x: PostgreSQL 16→17 CNPG major upgrade, Redis→Valkey, MinIO→S3, then the 19.2 and 19.5 required stops. |
| `cpn-gitlab-upgrade` | Use when bumping or rolling out a routine socle GitLab upgrade within 19.x: chart/operator pair, releases.yaml, operator pre-patch, migrations, webservice/sidekiq scale-up. |
| `cpn-keycloak-bitnami-migration` | Use when migrating a socle Keycloak off the frozen Bitnami chart onto codecentric/keycloakx: chart port, 26.6→26.7 step, CNPG ownership handover, cutover, cleanup. |
| `cpn-maintenance` | Use when maintaining the org's repos, fleet, and runtimes: renovate and language dependency bumps, nixpkgs/runtime upgrades, and the issue → PR → land → post-merge validation loop. |
| `cpn-merge` | Use when merging a reviewed PR in this repo: DoD ledger, threads, CI, and human approval gates, then land through the merge queue (rebase). |
| `cpn-pi-transition` | Use when auditing or moving GitHub Project issues between Product Increment iterations, reconciling PI and release milestones, or preparing an end-of-PI release review. |
| `cpn-release-notes` | Use when preparing, updating, or reviewing a human-readable dso-console release note for an RC or stable release. |
| `cpn-release-patch` | Use when cutting a patch hotfix in this repo: the milestone's merged PRs are the backport set, duplicated onto the base tag with plain git. |
| `cpn-sonarqube-upgrade` | Use when upgrading a socle SonarQube Community Build via sonarqube.chartVersion, one step at a time, or when its pod crashloops after a restart (JMX agent download). |

### Software development

Operates on code: the authoring family, the local code loop, and the GitHub review loop (issue, PR, comment, discussion, triage).

| Skill | Description |
| --- | --- |
| `cpn-commit` | Use when committing in this repo: conventional commit shape enforced by commitlint. |
| `cpn-converge` | Use when a branch stack needs  onto moved main, conflicts or divergent changes block the repo, or a PR's review threads, DoD ledger, and red required checks need reconciliation before landing. |
| `cpn-create-skill` | Use when creating, changing, evaluating, or standardizing a skill in cloud-pi-native/console, especially when its scope, Agent Skills structure, triggering, or comparative evidence must be defined. |
| `cpn-dev` | Use when contributing to this repo: issue-first lifecycle, workspace isolation, quality gates, PR workflow, or local Playwright E2E testing. |
| `cpn-discussion` | Use when opening, answering, converting, or closing a GitHub discussion in this repo: RFC framing, French prose, category by purpose, conversion to issue when converged. |
| `cpn-edit` | Use when a write-phase change needs authoring conventions: match edited files to a topic in the index and load its reference (TS, console domain code, k8s/helm, prose, GitHub text, skills). |
| `cpn-issue` | Use when drafting or revising issue titles and descriptions, opening, triaging, or closing an issue in this repo, including epics and their GitHub sub-issues. |
| `cpn-issue-refine` | Use when iterating a problem to convergence inside its GitHub issue via research and comments before deriving the PR. |
| `cpn-milestone` | Use when provisioning, assigning or auditing GitHub milestones: milestone shape and title convention, release planes per org, drift audit, rename backfill. |
| `cpn-pr` | Use when drafting or revising pull request titles and descriptions, opening, updating or triaging a PR, rebasing its branch, or resolving pull request conflicts in this repo. |
| `cpn-project` | Use when boarding an issue or PR on the Socle project or setting its Status to the real phase: runtime resolution of the board and field ids, onboarding, transitions, drift audit. |
| `cpn-review` | Use when reviewing a PR or reconciling its review threads in this repo: ticket/Epic scope, documentation and downstream impact, French findings, DoD ledger, never merge. |
| `cpn-test` | Use when running or interpreting the console test stack — unit, e2e, migration validation or the SonarQube gate — before pushing or on red CI. |
| `cpn-triage` | Use when triaging issues or PRs in this repo, one item or the whole backlog: sweep untriaged items, fill every empty derivable field, and requalify items whose evidence moved after triage. |

### Security

Audit surfaces around the sks-audit umbrella.

| Skill | Description |
| --- | --- |
| `cpn-audit` | Use when auditing fleet or org health: security alerts, redteam, CI failures, alerting, Flux readiness, k8s events, SDLC efficiency, source-code audits — dedup, file findings, fastlane fixes. |

### Productivity

Operates on information about work: planning, board loops, reporting, context, docs, wiki.

| Skill | Description |
| --- | --- |
| `cpn-context` | Use when working in a cloud-pi-native's repos or operating the agent harness (any harness — Hermes, Mistral Vibe, AutoClaw, dsh): the ecosystem map, environment facts, and harness references. |
| `cpn-doc` | Use when documenting a cloud-pi-native project: canonical docs/ and documentation repos (fiches, ADRs) under PR, and the repo wiki as index (enable it, keep Home.md current, direct push). |
| `cpn-iterate` | Use when running a board-driven work loop across cards: pull the next card, run the unit lifecycle, stop on empty active column, BLOCKED parking, or exhausted budget. |
| `cpn-plan` | Use when planning a milestone from a goal: converge the direction, decompose into dependency-ordered units, fill the milestone with triaged, boarded issues and delivery dependencies. |

### Autonomous AI agents

Agent orchestration and substrate: workspaces, fan-out, swarm, identity switching.

| Skill | Description |
| --- | --- |
| `cpn-async` | Use when splitting multi-unit work into parallel, isolated git worktrees (depth-tree fan-out) and landing as independent plain `gh pr` merges. |
| `cpn-delegate` | Use when isolating one unit of work in a fresh git worktree — the default working surface for every implementation unit. |
| `cpn-swarm` | Use when distributing a task across a cluster of agents over A2A — route by capability need, machine resource, and runner pressure, optionally in a disposable sandbox. |

## Development

Dependencies are managed with [mise](https://mise.jdx.dev/) (`mise.toml`):

```bash
mise install        # install the pinned tools (python)
mise run check      # validate the catalog: manifests, frontmatter, stale paths
```

The same check runs in CI (via mise) on every pull request and merge-queue
batch.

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
