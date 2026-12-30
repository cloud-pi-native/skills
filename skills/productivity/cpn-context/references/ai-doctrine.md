# The State's AI doctrine for software

Source: [Doctrine IA n°2, *Utilisation de l'IA pour le développement logiciel au
sein de l'État*](https://archives.numerique.gouv.fr/documents/301/Doctrine_IA_2.pdf),
version 1.0, 3 December 2026. Rules R1 to R17 are mandatory, with a grace period
until 31 March 2027 for R7 to R13 and R17. This file says what they mean for an
agent working in `cloud-pi-native`. It is a summary: the document wins, and a
doubt about a rule goes to a person.

Read it before merging, approving, delegating, touching CI, adding a dependency,
or when a request seems to conflict with a rule.

## What the agent does

| Rule | For the agent | Skill |
| --- | --- | --- |
| R1 — a person answers for every change | Prepare and prove. Never approve or merge: « les agents IA ne disposent pas du droit de fusion » | `cpn-merge`, `cpn-review` |
| R2 to R4 — commercial AI tools | Never open sensitive or classified data with a tool that was not cleared for it, nor work through a personal or shared account of that tool. In doubt, stop and ask | — |
| R9 — secrets and production | Never read, print or send a secret. One that shows up in a contribution, merged or not, is compromised: report it so that it is revoked and renewed. Never connect to production or open real production data, whatever the tool | `cpn-audit` |
| R10 — AI code is an outside contribution | Tests get the same scrutiny as code. On critical code, never work end to end alone, and ask for two reviewers when the team can. Code and dependency scans (SAST, SCA) must run on every contribution: report a repo without them | `cpn-review` |
| R11 — dependencies | A dependency you propose is a candidate: check its identity, version and origin before installing it. A person validates critical or risky ones | `cpn-maintenance` |
| R12 — CI/CD | Propose the change on a working branch, never apply it alone: a person validates it. Our habit: say in the PR that it touches CI | `cpn-pr` |
| R13 — history and logs | Branch, commit and open a PR. Never rewrite, change or delete a shared or protected branch, a tag or a signature. Never write to the logs | `cpn-converge` |
| R14 — traceability | Mark every AI-assisted contribution. Keeping what explains the agent's choices (reasoning, tools called) is recommended | `cpn-commit` |

## What a skill cannot guarantee

R6: « La sécurité de la chaîne de développement ne repose jamais sur les seules
consignes ». The forge, the CI and the execution environment must enforce the
rules. Never present a skill as proof that one is met.

These parts of the doctrine are not covered yet. Say so when they matter:

- R7, isolated execution and an identity distinct from the developer's:
  [issue 33](https://github.com/cloud-pi-native/skills/issues/33).
- R8, checks on imported skills and agent configuration; R9, a blocking secret
  scan; R14, the harness and the model named automatically in each contribution:
  [issue 34](https://github.com/cloud-pi-native/skills/issues/34).
- An agent without merge rights on the forge: `cpn-merge`, Rights to check.

R5 and R15 to R17 (usage reports, vendor choice, contractors) concern the
organization, not the agent's work. R18 to R20 are guidance.
