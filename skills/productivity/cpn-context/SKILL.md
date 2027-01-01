---
name: cpn-context
description: >-
  Use when working in a cloud-pi-native repo or operating the agent harness
  (Hermes, Mistral Vibe, AutoClaw, dsh): org rules, access probes, which cpn
  skill owns what, and harness references.
license: Apache-2.0
metadata:
  version: 0.4.1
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
---

# Org and harness context

Read `references/cloud-pi-native.md` once per session, before the first write
in a cloud-pi-native repo. It holds the org rules every other skill assumes:
language, commits, pull requests, landing and access.

Read `references/ai-doctrine.md` when a task touches approval, merging,
delegation, CI, dependencies, secrets or Git history: the State's mandatory rules
for AI in software development, and what they mean for an agent.

## Which skill owns what

| Concern | Skill |
| --- | --- |
| Settling a direction before an issue | `cpn-discussion` |
| Issues, epics, refining an unclear issue | `cpn-issue` |
| Labels, milestone, assignee, fields | `cpn-triage` |
| Socle board cards and Status | `cpn-project` |
| Planning a milestone, working through the board | `cpn-plan`, `cpn-iterate` |
| Worktrees and parallel work | `cpn-delegate` |
| The local loop, code conventions, tests | `cpn-dev`, `cpn-edit`, `cpn-test` |
| Commits | `cpn-commit` |
| Opening and updating a PR | `cpn-pr` |
| Reviewing a PR | `cpn-review` |
| Rebases, conflicts, red checks | `cpn-converge` |
| Merge handover, follow-up | `cpn-merge` |
| Docs, and the record that closes a unit | `cpn-doc` |
| Changing a skill, including for a lesson | `cpn-learn` |

When two skills disagree, the owner in this table wins. Report the
disagreement so the other one gets fixed.

## Working rules

- Use the smallest path that does the job. A question or a local edit needs no
  issue, board card or worktree. Those start when a change is going to a PR.
- Prefer the root cause over a patch that leaves debt. If only a patch is
  possible now, say so.
- Claims such as pushed, landed or merged come from a read-back, not from a
  command's success line.
- A child agent's report is a claim. Check the result yourself.
- When a requirement is missing, report `BLOCKED: <requirement> — <evidence> —
  <recovery>`. Never narrow the scope silently.
- When work starts, goes to review or closes, move the linked issue's planning
  status with it: `cpn-issue`, Issue statuses.
- Track multi-step work with the harness's own todo list or board. The issue
  stays the record; do not copy it into a second list.

## Environment facts

- `origin/main` may be protected by rulesets, and the classic
  branch-protection endpoint reports such a branch as unprotected.
- Org-wide sweeps skip archived and empty repos:
  `gh repo list cloud-pi-native --json name,isArchived,defaultBranchRef`. In
  a search query, add `archived:false`.
- To push under a given `gh` account, use `scripts/push.py`. It pushes one
  commit as a branch without force, reads the remote head back, and restores
  the account it started from.

## Harness references

Skill bodies name no harness command. Load the file of the harness in use when
you need its board, delegation, scheduler, configuration or install paths:

- Hermes: `references/hermes.md`
- Mistral Vibe: `references/vibe.md`
- AutoClaw: `references/autoclaw.md`
- dsh (the DeepSeek harness): `references/dsh.md`

Read `references/harness.md` only to add a harness or to find the neutral name
of a primitive.

## Pitfalls

- An expired `gh` token or a missing right breaks every later step. Probe
  first.
- Do not invent an org fact that the reference does not carry. Probe the repo,
  then update the reference.
