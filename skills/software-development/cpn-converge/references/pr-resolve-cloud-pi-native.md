# Cloud-pi-native PR Resolution Specifics

Load when reconciling review threads on a cloud-pi-native org PR — these
override the the cloud-pi-native org defaults while the generic gates in SKILL.md still
apply.

- Repos: `cloud-pi-native/*`; the strictest repo (`console`) blocks
  self-approval via branch protection → a verbal `lgtm` suffices (merge
  itself stays in the dev-workflow / `gh pr merge`).
- Heavyweight e2e at land time (high-impact PRs): schema, auth/Keycloak,
  syncs, critical product paths — run the manual merge queue as a pre-check;
  console workflow `workflow-merge-queue.yml`, id `243523481`, run against
  the PR head ref — the run checks that ref, it does not enqueue the PR or
  replace checks on the actual merge group:
  `ref=$(gh pr view <N> --repo cloud-pi-native/console --json headRefName --jq .headRefName) && gh workflow run workflow-merge-queue.yml --repo cloud-pi-native/console --ref "$ref"`.
- Artifact language: **French**.
