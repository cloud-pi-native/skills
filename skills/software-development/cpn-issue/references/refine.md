# Refining an issue to convergence

Read this when an issue exists but its problem is still unclear: some facts
are missing or a direction is not decided. If the problem cannot be stated at
all, go back to `cpn-discussion`. This loop writes French comments, never
product code.

## Procedure

1. Read the body and every comment. List the open questions for yourself; do
   not post the list.
2. Sort each question:

   | Question | Who settles it | How |
   | --- | --- | --- |
   | A fact is missing | The agent | Research it, several facts in parallel if useful |
   | A choice between directions | A person | Ask one question at a time, with the reason |
   | "How should this look or behave?" | A person | Build a cheap prototype and link it; the person picks |
   | Access or data is missing | Whoever has it | A precise checklist |

3. Test the premises before you build on them. The body's claims are
   hypotheses: read the live system, the code at `origin/main` or the page it
   cites. Search for any skill, script or file it names, because it may not
   exist. Recount any "N places" or "only X" claim.
4. Post one comment per settled question: the decision first, then its
   evidence. No draft lists, no research log. A reference worth keeping goes
   into the body's Références section.
5. Stop when no question is open and the body holds a clear problem and a
   **Définition du fini** that can be checked. Then hand over to `cpn-dev`.

Parallel research uses one child agent per fact, read-only, each told to post
or return only its conclusion: `cpn-delegate` `references/fan-out.md`.

## Pitfalls

- A question with no precise wording ("étudier X") is not ready. Find out
  what decision it blocks, then ask that.
- Asking a person two questions in parallel gets the same question answered
  twice in different words.
- Choosing between your own prototypes takes the decision away from the
  person who owns it.
- A configuration that exists is not proof that it works. Check that its
  effect reaches the place the issue cares about.
- An ordered fix can be wrong in its order alone: re-provisioning before the
  source is changed replays the old source.
