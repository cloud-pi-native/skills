# Closing Record

The closing step of every unit of work. A work loop reads this file when it
reaches its end, so that the next person or agent can do the same work without
this session. A unit without its record is not done.

Do it twice, and keep each pass short: before the PR opens, so that the update
is in the same diff, and again once a person has merged and the result is
known, because landing and the running system teach things too.

## 1. Correct the docs

Ask what a reader of the docs would now get wrong, then correct it:

| The unit changed | Correct |
| --- | --- |
| behavior, an option, a command, an address | the page in `docs/` or the `README.md` that states it, in the same PR |
| how something is run, checked or repaired | the runbook that states it |
| what users or operators of the platform read | the page in the documentation repos: `documentation-repos.md` |
| a choice between real alternatives | an ADR, once the user agrees: `documentation-repos.md`, ADR authoring |
| nothing a reader relies on | nothing |

Search for the old name or value to find the pages. Correct the page that is
wrong; do not add a second one beside it. A page in another repo gets its own
PR.

Once the unit's PR is merged, a correction is a new PR with `Refs` to the same
issue. Hand it over and go on: the next unit does not wait for its merge.

## 2. Record the lesson

A lesson would have saved time or prevented a mistake, and the code, the
history and the docs do not already say it. Typical signs: a step failed for a
reason you did not expect, the user corrected you, a check passed and the
result was still wrong, or you had to work out a procedure.

Write it as an instruction with its reason: when you see X, do Y, because Z.
Put it where it would have warned you:

| The lesson holds for | Home |
| --- | --- |
| one repo | its `AGENTS.md` or its page in `docs/`, in the same PR |
| the way of working, or several repos | the catalog skill that owns the step, in its own PR on `cloud-pi-native/skills`, per `cpn-learn` |
| one machine, one account or one person | the memory of the harness, never a repo |
| this event only | a comment on the issue |

- Correct the line that was wrong or missing, often under `## Pitfalls`. A new
  skill needs a job that no existing skill owns.
- One lesson, one home. Link to it from elsewhere.
- Record what was checked, not what was guessed.

## 3. Say what was recorded

End the report of the unit with one line, in French:

```text
Consigné : <page ou skill, avec le lien>
Consigné : rien, parce que <raison>
```

"Rien" is a good answer for a routine unit. A missing line is not.

## Limits

- Most repos here are public. Leave out the content of private repos, the
  details of an environment or an incident, personal data and secrets. If the
  lesson makes no sense without them, it goes to
  `documentation-interne-socle`, never with a secret.
- An open weakness is reported in private, per the org's `SECURITY.md`. It is
  not a lesson until it is fixed.
- Recording approves nothing: a person reviews and merges the change
  (`cpn-merge`).
