# cloud-pi-native Swarm Specifics

Load when working in any cloud-pi-native repository.

## Org identity

- Target repo: any `cloud-pi-native` repo — resolve it from the task or
  the checkout (`gh repo view --json nameWithOwner --jq .nameWithOwner`);
  `console` is the most-worked reconciliation repo
  (`gh issue view <N> --repo "$REPO"`).
- Record the enumerated units (capability tag, target machine, resource
  weight) in the linked issue **before** dispatching — org convention, same
  as the linked-issue record.
- Artifact language (issues) is **French**.

## Routing deltas vs the generic procedure

- A few sibling PRs in one repo is `cpn-async` territory (git
  workspaces), never a swarm; one unit alone is `cpn-delegate`.
- The one-way escalation `cpn-delegate` → `cpn-async` → `cpn-swarm` applies;
  no swarm for one unit, no fan-out before the issue ledger is settled.
