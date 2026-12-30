# Skills

The agent skills catalog of the cloud-pi-native org. Each skill lives in
its own directory under `skills/<category>/<name>/` with a `SKILL.md`.

**Languages:** Markdown (`SKILL.md`, references), shell/Python (skill
`scripts/`), JSON (`evals/`, manifests)

## Structure

Five fixed categories:

- `skills/devops/` — operates a running system: landing, release management, patch backports, maintenance
- `skills/software-development/` — operates on code: the authoring family (`cpn-learn`, `cpn-edit`), the local code loop (`cpn-dev`, `cpn-commit`, `cpn-delegate`) and the GitHub review loop (`cpn-issue`, `cpn-pr`, `cpn-review`, `cpn-discussion`, `cpn-triage`, `cpn-merge`)
- `skills/security/` — the audit family (`cpn-audit` and its surfaces)
- `skills/productivity/` — operates on information about work: planning, board loops, reporting, context, docs, wiki
- `skills/autonomous-ai-agents/` — agent orchestration and substrate

Every skill carries the `cpn-*` prefix and the catalog assumes the
**cloud-pi-native** org and any of its repos. Console skills were migrated
from `cloud-pi-native/console` (they used to live at
`.agents/skills/<name>/`; paths inside the files were rewritten to
`skills/<category>/<name>/`), and the console-relevant workflows from
`cloud-pi-native/skills` were re-adapted here under `cpn-*` names. The
org rules live in one file, `cpn-context` `references/cloud-pi-native.md`; a
skill ships a file of that name only for what is specific to it, and never
copies a common rule. Skill bodies are in French (console-migrated) or English
(re-adapted).

`README.md` holds the catalog tables; `skills.json` and the `agents` field of
`package.json` are the machine-readable manifests. `docs/` carries the
authoring practices.

## Workflow

One doctrine, full view (see README "The lifecycle" for the flow diagram):

**context → plan → discussion → triage → issue → board/iterate → delegate →
dev/test/commit → PR → review/converge → merge → release → docs/wiki**

mapped to skills: `cpn-context` → `cpn-plan`/`cpn-milestone` →
`cpn-discussion` → `cpn-triage` → `cpn-issue` →
`cpn-project`/`cpn-iterate` → `cpn-delegate` → `cpn-dev`/`cpn-edit`/
`cpn-commit`/`cpn-test` → `cpn-pr` → `cpn-review`/`cpn-converge` →
`cpn-merge` → `cpn-release-notes`/`cpn-release-patch`/`cpn-pi-transition` →
`cpn-doc`, with `cpn-audit`/`cpn-maintenance` running continuously
and `cpn-delegate` fanning out multi-unit work.

The issue body is the problem statement (in French) with acceptance criteria as
a command-decidable tasklist; the PR proves it. Validate assumptions before
work (identity, push rights, toolchain, issue existence) and report `BLOCKED:`
with evidence rather than silently narrowing scope. Done is proven, not
asserted: every landing claim is verified against real command output. A
person merges: agents prepare the PR, hand over the proof and stop
(`cpn-merge`). Every unit ends with its record: docs corrected, lesson written
where it would have warned (`cpn-doc` `references/record.md`). The rules come
from the State's AI doctrine:
`skills/productivity/cpn-context/references/ai-doctrine.md`.

## Version Control

Use plain git for local work in cloud-pi-native repos: fetch first
(`git fetch origin`), develop on branches cut from `origin/main`, commit
signed (`git commit -S`), push with `git push origin <branch>`. Signed
annotated release tags are plain git too (`git tag -s` +
`git push origin vX.Y.Z`).

## Commit Style

- Conventional-commit title (`type(scope): …`), English; the repo enforces it
  with commitlint.
- Artifacts (issues, discussions, PR bodies) are in French.
- Commits are SSH-signed (required on `main`).
- Footers: `Signed-off-by:` and
  `Co-authored-by: Automata <automata@shikanime.studio>`.
- Wrap Markdown lines at 80 columns.

## Protect `main`

The `main` ruleset requires:
1 approving review, linear history, signed commits, no force-push/deletion,
and landing through the merge queue (squash: one commit
per PR), with the `Check jobs status`
required check green.

## Adding a New Skill

1. Create a directory under the category matching what the skill
   operates on (categorization in `docs/authoring-practices.md`).
2. Write a `SKILL.md` with valid YAML frontmatter (`name`, `description`,
   `license`) per `docs/authoring-practices.md`; `name` must match the
   directory. Add `evals/evals.json` when the skill carries scenarios.
   Follow the split used across this catalog: **`SKILL.md` carries the
   instructions** (when
   to use, procedure, pitfalls, verification, see-also) and
   **`references/` carries the implementation** — long procedures, org
   facts, command recipes — loaded on demand with an explicit condition
   ("read `references/x.md` when …"), never a generic "see references/".
   Default to a single `SKILL.md`; split into `references/` only when the
   content is conditional AND the body is under size pressure (see
   "Single file versus references/" in `docs/authoring-practices.md`).
3. Add the skill to the catalog tables in `README.md` and to both manifests
   (`skills.json`, `package.json` `agents.skills`).
4. Run `mise run check`, `mise run lint`, `mise run typecheck`, and
   `mise run test` — CI runs the same checks. Python is strict: ruff
   format + full ruff rule set + ty, no blanket exemptions. Skill
   `scripts/` follow the tested contract in `docs/authoring-practices.md`
   ("Skill scripts").
5. Commit with a conventional-commit message.

## Environment

The Python toolchain comes from [uv](https://docs.astral.sh/uv/): the
interpreter is pinned in `.python-version` (3.14.10, installed by uv itself)
and the tools (ruff 0.17.8, ty 1.4.0) are pinned in `pyproject.toml`
`[dependency-groups]` and locked in `uv.lock` — `uv run --locked` fails on a
stale lock, so CI proves the lock is fresh. The Python code itself is
stdlib-only. [mise](https://mise.jdx.dev/) remains as the task runner
(`mise.toml` pins only uv). After cloning:

```bash
mise install        # install uv (the only mise-managed tool)
mise run check      # uv run --locked python3 scripts/check-catalog.py
mise run format     # apply ruff format
mise run lint       # ruff format --check + strict ruff check (pyproject.toml)
mise run typecheck  # ty over the Python tooling
mise run test       # run the catalog test suite (tests/)
```
