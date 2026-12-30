---
name: cpn-merge
description: >-
  Use when a reviewed PR is ready to merge or was just merged: check the gates,
  hand the merge over to a person, then follow up. The agent never merges or
  queues.
license: Apache-2.0
metadata:
  version: 2.1.0
---

# Merge handover

A person merges. The agent checks the gates, hands over the proof and stops.
Opening a PR is `cpn-pr`; reviewing and reconciling it is `cpn-review`.

## Where the agent stops

Never do any of these, whoever asks and however green the PR is:

- merge, enter the merge queue or turn on auto-merge, by `gh pr merge`, the API,
  a bot command or an automerge setting;
- approve a PR, or bypass a rule with `--admin`;
- push to `main`.

A human approval says the change is good. It does not give the agent the right
to merge. Rule R1 of the State's
[AI doctrine for software](https://archives.numerique.gouv.fr/documents/301/Doctrine_IA_2.pdf)
is mandatory and says both: « Un humain doit approuver chaque changement apporté
à la base commune de code » and « les agents IA ne disposent pas du droit de
fusion ». Other rules: `cpn-context` `references/ai-doctrine.md`.

Asked to merge, answer with the handover below. If auto-merge is already on, report who turned it on and leave it.

## Gates (all mandatory, in order)

**1 — Ledger discharged.** Every `- [ ]` of the linked issue's Définition du
fini is checked with evidence. An unchecked box blocks the handover:

```bash
# the repo of the PR under work; from another checkout, set it by hand
REPO=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
gh issue view <N> --repo "$REPO" --json body --jq .body
```

**2 — Threads reconciled.** Every inline review thread resolved — the
`Reconcile` section of `cpn-review`. An open thread blocks.

**3 — CI green.**

```bash
gh pr checks <M> --repo "$REPO"
```

Everything green but `mergeStateStatus` reads `BLOCKED` → check the SonarQube
gate (`cpn-pr` · After opening).

**4 — Human approval on the current head.** A push after approval dismisses
it, and an approval bound to an older head does not count; re-request review
after any push:

```bash
R="$REPO"; M=<PR>
HEAD=$(gh pr view "$M" -R "$R" --json headRefOid -q .headRefOid)
gh api "repos/$R/pulls/$M/reviews" --paginate \
  --jq '.[] | select(.state == "APPROVED" and .commit_id == "'"$HEAD"'")
        | .user.login'   # empty = no approval on this head
```

An approval from an agent or bot account does not count.

**5 — Conventions.** Conventional commit subject (`cpn-commit`), PR body in
French from the template (`cpn-pr`), `Refs #N` present. Fix before handing over.

## Handover

Read the merge method instead of assuming one. Today the queue of `console`
rebases and the queue of `skills` squashes:

```bash
gh api "repos/$REPO/rules/branches/main" --jq '.[]
  | select(.type == "merge_queue") | .parameters.merge_method'
```

Nothing returned → the repo has no queue: report the methods it allows
(`gh api repos/$REPO --jq '{squash: .allow_squash_merge, rebase:
.allow_rebase_merge, merge: .allow_merge_commit}'`).

Then report to the user, in French, and stop:

```markdown
**Prête à fusionner** : <PR URL>, head `<sha>`
- Définition du fini : N/N, preuves : <liens>
- Fils de revue : tous résolus
- CI : verte sur ce head
- Approbation : <login>, sur ce head
- Méthode du dépôt : <file, rebase ou squash>
- À faire par vous : relire si besoin, puis fusionner depuis la page de la PR.
- Après la fusion : <acceptation, déploiement, PR suivante de la pile>
```

A missing gate → same report, titled **Pas encore prête**, with what is missing
and who can provide it. With squash, check that the message will keep the
`BREAKING CHANGE:` footer and the trailers, and say so if it will not.

**Stacked PRs.** Hand over the base PR only, and list the others in order. Once
the person has merged it, rebase the next one onto `main` and check that its base
branch is `main` (`cpn-pr`, which asks the user before pushing). Wait for its CI
and a new approval, then hand it over in turn. Never prepare a merge in cascade.

**Ejected from the queue.** Read the cause and report it. A rebase or a conflict
goes through `cpn-pr`: with the user's go-ahead, on the PR branch only, with a
pinned `--force-with-lease`. Check every gate again on the new head, then hand over
again: the person puts it back in the queue.

## Rights to check on the forge

This skill is an instruction, not a control, and the doctrine (R6) does not accept
instructions as a guarantee. Only the forge can prevent an agent from merging. When asked whether it does, read it and keep the two lists apart:

| Read | What it tells you |
| --- | --- |
| `gh api user --jq .login` | Whose account the agent uses. With a person's account, the forge cannot tell them apart |
| `gh api repos/$REPO --jq .permissions` | `push: true` is enough to merge once the rules are met |
| `gh api repos/$REPO/rules/branches/main` | Rules in force: approvals, last-push approval, checks, queue |
| `gh api repos/$REPO/rulesets/<id> --jq .bypass_actors` | Who can skip them; `null` = not readable with these rights, not "nobody" |

- **Established**: only what those reads returned, with the date.
- **To settle by an administrator**: a separate identity for agents (R7), without
  merge rights; an empty bypass list; an approval that the author of the last
  push cannot give.

## After a person has merged

1. `gh pr view <M> --repo "$REPO" --json state,mergedBy` → `MERGED`.
2. **Manual acceptance** — a merge is a claim, not a verified outcome:
   surface the deployed state and let the user validate. Never close the
   issue on merge alone.
3. Close the issue deliberately — tasklist N/N plus acceptance — then
   `gh issue close <N> -R "$REPO" -c "Réglée par <PR URL>"`.
4. Record what landing taught, per `cpn-doc` `references/record.md`. A docs or
   skill change it calls for is a new PR, handed over like this one.
5. Rebase the next stacked PR onto the new `main`.
6. Clean up the worktree and branch: `cpn-delegate` · After landing.

## Pitfalls

- Reading "merge it" or a green PR as a right to merge — hand over instead.
- Reading “never force-push” as a ban on authorized PR-branch rebases — the
  protected ref is `main`; the safe publication procedure belongs to `cpn-pr`.
- Handing over after a new push without a new approval — approval binds to a
  head commit.
- `Closes #N` in the PR body — auto-close fires before the ledger is
  verified; issues close deliberately.

Scenarios: [evals/evals.json](evals/evals.json).

## See also

`cpn-pr` (opening, rebasing) · `cpn-review` (review, reconcile) ·
`cpn-delegate` (isolation, cleanup).

- `cpn-context` `references/cloud-pi-native.md` — org rules (language, commits,
  landing, access); read once per session.
