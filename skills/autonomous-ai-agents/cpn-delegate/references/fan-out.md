# Parallel fan-out

Read this when several units run at once, each in its own child agent.

## Contents

- [Split](#split)
- [Dispatch](#dispatch)
- [Verify and hand over](#verify-and-hand-over)
- [Measurement](#measurement)
- [Pitfalls](#pitfalls)

## Split

- A unit is independent only if its files are disjoint from its siblings'
  and it imports none of their new code. Otherwise it is a dependent unit.
- Independent units all start from `origin/main`.
- A dependent unit starts from its parent's branch:
  `git worktree add ../<repo>.<unit> -b <branch> <parent-branch>`.
- A unit that needs two others waits until both have landed, then starts
  from the updated `origin/main`.
- Write down the units, their dependencies and the check that proves each
  one before starting any child. Start with about three children at a time:
  each one costs its own context.

## Dispatch

Start one child per unit with the harness's own delegation tool
(`references/harness-delegation.md`). Never bundle two units. The child does
not see this conversation, so its goal carries:

- the worktree path and branch, and the files the unit owns;
- the check that proves it, and the exact command;
- the commit shape (`cpn-commit`), including the co-author trailer;
- the issue number, and that PR bodies are in French;
- whether it stops at the commit or opens the draft PR.

Correct a running child instead of starting a second one on the same unit.

## Verify and hand over

A child's report is a claim. In each worktree, before pushing:

```bash
git status --porcelain            # empty: a child that died leaves edits
git log -1 --format=%B            # intended subject and trailer
git diff --stat origin/main...HEAD
```

Then re-run the unit's own check. Open one PR per unit with `cpn-pr`, which
owns the duplicate check and the issue link, and hand it over with `cpn-merge`:
a person merges. No child merges, queues or approves either. For dependent PRs,
hand over the base first and stop. Once it is merged, rebase the next one onto
the new `main`, because the queue rewrites the parent's commits:

```bash
git rebase --onto origin/main <old-parent-tip> <branch>
```

Collect what each child learned before you retire its worktree, because its
session is the only other copy: `cpn-doc` `references/record.md`. Retire each
worktree as in `SKILL.md`, After landing.

## Measurement

Reading many issues or repos in parallel uses no worktree and no commit. It
produces one output file per child.

1. Slice the set so no item is in two slices, and prove it with a count.
2. Write one contract file that every child reads: the verdict words, the
   output format, and the access facts already checked (which hosts answer,
   which account sees the board).
3. Size a slice by the items to measure, about 12, not by the number of
   issues. One item costs at least two tool calls, and a child that runs out
   of calls writes nothing.
4. Each child creates its output file first and rewrites it after every
   item, so an interrupted child still leaves usable rows.
5. Check each file with a script, then aggregate with a script. Try the
   check on one good file and one bad file first: a check that passes
   everything, or fails everything, is itself wrong.
6. Re-run one read that a child called impossible before you accept it.
   Children report their own tool failures as facts about the system.

## Pitfalls

- Units that share files meet again as merge conflicts. Fix the split, not
  the conflict.
- A formatter run on the whole tree adds unrelated files to the unit. Run it
  on the unit's files.
- A commit hook that refuses a child's commit is a result to report. Never
  bypass it with `--no-verify` or `core.hooksPath`.
