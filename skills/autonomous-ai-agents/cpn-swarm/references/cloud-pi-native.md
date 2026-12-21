# cloud-pi-native Swarm Specifics

Load when working in the cloud-pi-native/console repository.

## Org identity

- Default reconciliation repo: `cloud-pi-native/console`
  (`gh issue view <N> --repo cloud-pi-native/console`).
- Record the enumerated units (capability tag, target machine, resource
  weight) in the linked issue **before** dispatching — org convention, same
  as the shikanime linked-issue record.
- Artifact language (issues) is **French**.

## Routing deltas vs the generic procedure

- A few sibling PRs in one console repo is `cpn-async` territory (jj
  workspaces), never a swarm; one unit alone is `cpn-delegate`.
- The one-way escalation `cpn-delegate` → `cpn-async` → `cpn-swarm` applies;
  no swarm for one unit, no fan-out before the issue ledger is settled.
