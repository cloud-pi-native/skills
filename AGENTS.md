# Skills

The agent skills catalog of the cloud-pi-native org. Each skill lives in
its own directory under `skills/<category>/<name>/` with a `SKILL.md`.

**Languages:** Markdown (`SKILL.md`, references), shell/Python (skill
`scripts/`), JSON (`evals/`, manifests)

## Structure

Categories mirror the Hermes built-in `skills/` folders:

- `skills/devops/` — operates a running system: landing, release management, patch backports, maintenance
- `skills/software-development/` — operates on code: the authoring family (`cpn-create-skill`, `cpn-code-authoring`), the local code loop (`cpn-dev`, `cpn-commit`, `cpn-delegate`) and the GitHub review loop (`cpn-issue`, `cpn-pr`, `cpn-review`, `cpn-discussion`, `cpn-triage`, `cpn-merge`)
- `skills/security/` — the audit family (`sks-audit` and its surfaces)
- `skills/productivity/` — operates on information about work: planning, board loops, reporting, context, docs, wiki
- `skills/autonomous-ai-agents/` — agent orchestration and substrate

Two skill families share the catalog:

- `cpn-*` — console-specific skills, migrated from `cloud-pi-native/console`
  (they used to live at `.agents/skills/<name>/`; paths inside the files were
  rewritten to `skills/<category>/<name>/`). Skill bodies are in French.
- `sks-*` — org-neutral lifecycle workflows re-adapted from
  `shikanime-labs/skills`. Where a skill ships `references/cloud-pi-native.md`,
  that file is the org reference (pointers to `references/shikanime.md`
  were rewritten to it); skills without one are copied as-is.

`README.md` holds the catalog tables; `skills.json` and the `agents` field of
`package.json` are the machine-readable manifests. `docs/` carries the
authoring practices.

## Workflow

One doctrine — the lifecycle is **discussion → issue → issue comments → PR**.
The issue body is the problem statement (in French) with acceptance criteria as
a command-decidable tasklist; the PR proves it. Validate assumptions before
work (identity, push rights, toolchain, issue existence) and report `BLOCKED:`
with evidence rather than silently narrowing scope. Done is proven, not
asserted: every landing claim is verified against real command output.

## Version Control

Use jj (Jujutsu), not git, for local work, like `cloud-pi-native/console`:
fetch first (`jj git fetch`), develop on bookmarks, push with
`jj git push -b <branch>`. Fall back to plain git only for the signed
annotated release tag (`git tag -s` + `git push origin vX.Y.Z`).

## Commit Style

- Conventional-commit title (`type(scope): …`), English; the repo enforces it
  with commitlint.
- Artifacts (issues, discussions, PR bodies) are in French.
- Commits are SSH-signed (required on `main`).
- Footers: `Signed-off-by:` and
  `Co-authored-by: Automata <automata@shikanime.studio>`.
- Wrap Markdown lines at 80 columns.

## Protect `main`

The `main` ruleset (copied from `cloud-pi-native/console`) requires:
1 approving review, linear history, signed commits, no force-push/deletion,
and landing through the merge queue (rebase), with the `Check jobs status`
required check green.

## Adding a New Skill

1. Create a directory under the Hermes category matching what the skill
   operates on (categorization in `docs/authoring-practices.md`).
2. Write a `SKILL.md` with valid YAML frontmatter (`name`, `description`,
   `license`) per `docs/authoring-practices.md`; `name` must match the
   directory. Add `evals/evals.json` when the skill carries scenarios.
3. Add the skill to the catalog tables in `README.md` and to both manifests
   (`skills.json`, `package.json` `agents.skills`).
4. Run `python3 scripts/check-catalog.py` — CI runs the same check.
5. Commit with a conventional-commit message.

## Environment

No dev shell is required: the validation script runs on plain `python3`.
