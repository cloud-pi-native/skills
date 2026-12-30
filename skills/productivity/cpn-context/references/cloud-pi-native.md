# cloud-pi-native org rules

The one file for rules that hold in every `cloud-pi-native` repo. Read it once
per session. A skill states only what is specific to it; add a rule here when a
second skill needs it, never as a copy.

## Scope and language

- Work targets `cloud-pi-native/*` repos. Resolve the repo from the task, else
  from the checkout: `gh repo view --json nameWithOwner --jq .nameWithOwner`.
  Outside the org, confirm the target with the user first.
- Issues, discussions, PR bodies and review comments are in **French**. Commit
  messages are in English. Labels, milestones and field options stay as stored.
- A repo's own `AGENTS.md`, `CONTRIBUTING.md` and `docs/agents/` win over this
  catalog where they differ.

## Issues, commits and pull requests

- Lifecycle: discussion (only if the direction is unsettled) → issue → PR.
- A PR needs an issue behind it. In `console`, documentation or typo changes
  with no functional effect are exempt (`CONTRIBUTING.md`).
- The body links the issue with `Refs #N`, never a closing keyword: issues close
  deliberately, once the result is checked.
- Commits are conventional and signed, with the trailer
  `Co-authored-by: Automata <automata@shikanime.studio>` on agent-assisted
  work: `cpn-commit`.
- Members push branches to `origin`, not to a fork.
- In `console` and `skills`, `main` takes changes only through the merge queue,
  after one approval on the current head and a green `Check jobs status`:
  `cpn-merge`. The queue sets the method: rebase in `console`, squash in
  `skills`. Other repos differ; read their rulesets first.
- Agents never approve, merge or queue a PR in any repo: they hand it over to a
  person. This is rule R1 of the State's AI doctrine, which is mandatory here:
  `ai-doctrine.md`.

## Access

Rights depend on the account, and a missing right often looks like missing
data. Probe before writing:

```bash
gh api user --jq .login
gh api "repos/$REPO" --jq '{push: .permissions.push, triage: .permissions.triage}'
```

- `triage: false` refuses every label, assignee, milestone and field write,
  each with a different misleading error (a milestone creation answers 404).
  Hand those writes to someone with the right; do not retry field by field.
- `orgs/cloud-pi-native/issue-fields` answers 404 for an account that may not
  read it. That does not prove the fields are absent.
- The `Socle` board reads as empty or `NOT_FOUND` for an account without board
  access. Never conclude that a card was deleted from that: `cpn-project`.
- `cloud-pi-native/.github` has no Discussions. Org-wide topics go to the
  `console` Discussions: `cpn-discussion`.
- When a call reports a rate limit: `gh-api-budget.md`.
