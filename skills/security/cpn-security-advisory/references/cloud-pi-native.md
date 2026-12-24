# cloud-pi-native (assumed org)

This catalog assumes all work targets the **cloud-pi-native** org only.

- Target repo: any `cloud-pi-native` repo — resolve it from the task or
  the checkout (`gh repo view --json nameWithOwner --jq .nameWithOwner`);
  `console` is the most-worked one. Artifact language (issues,
  discussions, PR bodies, advisories) is French; commit messages are
  English, conventional-commit, SSH-signed, with the
  `Co-authored-by: Automata <automata@shikanime.studio>` trailer.
- Push to `origin` only; PRs land on `main` through the merge queue
  (rebase) after one approving review and a green `Check jobs status`.
- PR↔issue linkage: `Refs #N`; never open a PR without an issue — except
  for a vulnerability fix, whose tracking item is the private repository
  security advisory (see below).
- Lifecycle: discussion → issue → issue comments → PR.
- Security policy: `cloud-pi-native/.github` `.github/SECURITY.md` asks not
  to open a public ticket for a security vulnerability; contact
  `cloudpinative-relations@interieur.gouv.fr`. Private vulnerability
  reporting is enabled on `console`; maintainers draft repository security
  advisories there.
