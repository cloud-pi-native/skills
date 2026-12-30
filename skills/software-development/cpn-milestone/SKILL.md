---
name: cpn-milestone
description: >-
  Use when creating, assigning, renaming, closing or auditing GitHub milestones
  in cloud-pi-native repos: semver titles, due dates, leftover items.
version: 0.5.0
author: Automata
license: Apache-2.0
metadata:
  hermes:
    tags:
      - github
      - milestones
      - release-management
    related_skills:
      - cpn-triage
      - cpn-project
      - cpn-plan
      - cpn-context
platforms:
  - linux
  - macos
  - windows
---

# Release milestones

Milestones follow each repo's own semantic versions. The delivery calendar of
the org is the `Socle` project (`cpn-project`), and Product Increments are
`cpn-pi-transition`. This skill owns the milestone itself. Assigning one while
triaging is `cpn-triage`; filling one from a goal is `cpn-plan`.

## Shape

| Field | Value |
| --- | --- |
| title | The version alone, `X.Y.Z`, such as `9.28.0`. No prefix, no code name |
| state | Open until the release ships, then closed |
| due_on | Only a confirmed ship date, never a guess |
| description | One line on the goal, optional |

A defect goes to the highest open patch of the current minor. A capability
goes to the next minor or major.

## Procedure

Creating, renaming and closing need the push or triage right. Without it the
API answers 404: report the milestone to create instead of retrying.

Create it only if the title is absent:

```bash
gh api --paginate "repos/$REPO/milestones?state=all" --jq '.[] | "\(.number) \(.state) \(.title)"'
gh api "repos/$REPO/milestones" -f title="<X.Y.Z>" -f description="<goal>"
```

Add `-f due_on=2030-01-15T12:00:00Z` for a confirmed date. GitHub refuses a bare
date, and midnight UTC shows as the day before in western time zones.

Rename with a PATCH. It keeps the number, the items and the history, which
deleting and creating again would lose:

```bash
gh api -X PATCH "repos/$REPO/milestones/<number>" -f title="<X.Y.Z>"
```

Before closing, list the open items and move or drop each one. GitHub closes
the milestone but leaves its items open:

```bash
gh api "repos/$REPO/milestones/<number>" --jq '{title, open_issues}'
gh issue list --repo "$REPO" --milestone "<X.Y.Z>" --state open
gh pr list --repo "$REPO" --state open --search 'milestone:"<X.Y.Z>"'
```

Read the milestone back after every write. For changes over several milestones
or repos, show the full table (repo, milestone, current value, new value) and
wait for approval.

## Audit

Report, without fixing: a shipped version whose milestone is still open, a
title that is not a version, an open milestone past its date, and delivered
items with no milestone.

## Pitfalls

- `gh issue edit --milestone` and `gh pr edit --milestone` take the title, not
  the number.
- An empty milestone field is honest; a wrong one misleads the release note.

## See also

- `cpn-context` `references/cloud-pi-native.md` — org rules (language, commits,
  landing, access); read once per session.
