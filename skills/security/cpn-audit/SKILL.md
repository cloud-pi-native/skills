---
name: cpn-audit
description:
  "Use when auditing fleet or org health: security alerts, redteam, CI
  failures, alerting, Flux readiness, k8s events, SDLC efficiency, source-code
  audits — dedup, file findings, fastlane fixes."
version: 1.14.1
author: Automata
license: Apache-2.0
metadata:
  hermes:
    tags:
      - audit
      - triage
      - security
      - github
      - kubernetes
      - flux
      - monitoring
    related_skills:
      - cpn-issue
      - cpn-async
      - cpn-maintenance
      - cpn-context
platforms:
  - linux
  - macos
  - windows
---

# Audit

Read a fleet or org surface, dedup against the filing repo, file uncovered
findings as issues, and fastlane small fixes. Read-only posture: an audit
never closes, dismisses, silences, acks, resolves, or re-triggers anything
— resolution is an operator decision.

The skill targets the cloud-pi-native org; filing repos and endpoints are
fixed per sweep surface in this skill's references. The fleet ledger —
known flappers and standing gap candidates — lives in
`references/findings-ledger.md`; read it before dedup. Live per-sweep
findings and resolutions go to the operational state dir, never into the
catalogued ledger.

## Org scope

This skill assumes the **cloud-pi-native** org only.

- Target repo: any `cloud-pi-native` repo — resolve it from the task or
  the checkout (`gh repo view --json nameWithOwner --jq .nameWithOwner`);
  `console` is the most-worked one. Artifact language (issues,
  discussions, PR bodies) is French; commit messages are English,
  conventional-commit, SSH-signed, with the
  `Co-authored-by: Automata <automata@shikanime.studio>` trailer.
- Push to `origin` only; PRs land on `main` through the merge queue
  (rebase) after one approving review and a green `Check jobs status`.
- PR↔issue linkage: `Refs #N`; never open a PR without an issue.
- Lifecycle: discussion → issue → issue comments → PR.

## Procedure

1. **Read the surface section**, including its pitfalls and fastlane
   scope. Deepen a read you cannot trust, or a path the feeds do not
   model, in a disposable sandbox, fanning out
   independent trials with `cpn-async`: promote findings, never the
   sandbox.

2. **Enumerate** with the surface's command and record its listed fields.
   Every section names its completion check, and a quiet read is not a
   clean surface. A vantage that answers Forbidden or BadRequest on this
   fleet is read from another vantage or declared unreadable — probe once,
   never retry-loop; a `BadRequest` names a suspect expression until one
   known-good expression (`up`) has answered on the same route and
   identity. `references/monitoring-reads.md` lists which proxies are
   dead and what works instead.

3. **Noise-filter conservatively.** Drop a class only when its section
   says so, and record the drop with its reason; an unexplained drop is a
   finding. Crashloops, probe failures, evicted pods, secret-scanning
   alerts, and cluster-level failures keep their item no matter how
   routine they look.

4. **Dedup** against the filing repo and the fleet ledger:
   `gh issue list -R <repo> --state open`, matching on object identity
   (repo+alert, object+reason, namespace/name), never on message text —
   flapping sources re-file every sweep otherwise. Tracked findings are
   listed in the report, never re-filed; known flappers in
   `references/findings-ledger.md` are dropped on sight, not re-verified.

5. **File each new finding** via `cpn-issue`, then `cpn-triage` for
   labels and assignment. One issue per stable object, updated by later
   runs — never one issue per occurrence. Filing is capped per sweep;
   findings past the cap go on the ledger's carry-over list and are
   re-checked and filed on a later run if still live.

6. **Fastlane small fixes** in the surface's eligible scope through the
   the fastlane gate, which applies in full. Ineligible or checks
   pending leaves the PR open, never waits.

7. **Note resolutions.** Findings resolved since the last sweep are
   listed and marked resolved in the ledger; the audit closes nothing
   automatically.

8. **Memory loop.** Before reporting: honcho_search this surface's audit
   and honcho_context for recurring context (findings that recur,
   remediations in flight, known flappers), re-verifying the top open
   items instead of rediscovering them. After reporting: honcho_conclude
   one line per durable lesson.

## Surfaces

Each surface has its own topic file under `references/` — load it for
the enumerate command, completion check, pitfalls, fastlane scope, and
deep-dive references:

| Surface | Topic file |
| --- | --- |
| GitHub security alerts | `references/github-security.md` |
| Advisory cross-check (403 fallback) | `references/advisory-crosscheck.md` |
| Perimeter redteam | `references/redteam.md` |
| CI failures | `references/ci-failures.md` |
| Alertmanager alerts | `references/alertmanager.md` |
| Flux readiness | `references/flux.md` |
| Kubernetes warning events | `references/kubernetes-events.md` |
| Fleet host health | `references/host-health.md` |
| SDLC efficiency | `references/sdlc-efficiency.md` |
| Source-code security audit | `references/code-security.md` |
| Resource efficiency | `references/resource-efficiency.md` |
| CronJob health | `references/cronjob-health.md` |
| Workload authentication failures | `references/workload-auth.md` |
| Reachability | `references/reachability.md` |
| TLS certificate expiry | `references/tls-expiry.md` |
| Scrape contract drift | `references/scrape-contract.md` |
| Remote-write attribution | `references/remote-write-attribution.md` |
| Inference model drift | `references/inference-models.md` |
| Sops integrity (`.enc.*` plaintext secrets) | `references/sops-integrity.md` |
| Node liveness and restart pressure | `references/node-liveness.md` |
| Stuck Terminating pods | `references/stuck-terminating.md` |

## Fleet runtime

- Proxy pins: never pin a proxy into a script or cron without a
  liveness check; strip `:8899` pins on sight and run bare.
  Detail: `references/fleet-runtime.md`.
- Dead vantages (svc-proxy Forbidden/BadRequest, org endpoints
  404): sweep per repo; a `BadRequest` is a suspect expression until
  `up` answers on that route, working vantages and fallbacks in
  `references/fleet-runtime.md` and
  `references/monitoring-reads.md`.
- Sweep-script and `gh` CLI traps (silent zero-sweeps, JSON shapes, cron
  approval blocks, secret scrubbing) and stale-branch remediation
  mechanics: the sweep script.
- KubeVirt/CDI virtualization surface (VMI Ready, virt-handler
  desired vs ready, CDI conditions, stuck DataVolumes; node-caused
  pod wedges cross-referenced, never filed): `references/kubevirt-cdi.md`.

## Verification

```bash
gh issue list -R <repo> --state open --search "<object identity>"
```

Report states: surface(s) read, findings found, drops with reasons,
issues filed (links), PRs left open, resolutions since last sweep, top
open items re-verified. The ledger is updated in the same run: new tracked
findings, confirmed resolutions, and carry-over.

## See also

- `cpn-context` — environment and harness facts, tool choice; read it
  first. When running under the Hermes harness, read `cpn-context`
  `references/hermes.md` for the harness primitives (execution ledger,
  board/kanban, delegation, CLI).
- `cpn-issue` — issue body shape for filed findings.
- `cpn-maintenance` (`references/renovate.md`) — owns renovate PR checks;
  the CI surface drops them.

## Cleanup

Resources an audit run or fixture eval leaves behind, and their
removal. Findings filed on
cloud-pi-native/console and #3678 are records, never
cleanup targets.

### State snapshots

Each filing sweep keeps dedup state under the state dir
(the harness-provided triage state dir — e.g. `$HERMES_TRIAGE_STATE_DIR`
under Hermes, else `~/.hermes/triage-state`):
`cronjob-sweep-state.json`, `tls-expiry-sweep-state.json`,
`remote-write-attribution-sweep-state.json`, and the advisory
state file. Removing one resets dedup identity: the next run
re-files every finding as new. Delete only when the surface
itself retires.

### Sweep workdirs and clones

The advisory cross-check clones repos under its `--workdir`.
Remove the clones dir after the run (`rm -rf <workdir>`);
throwaway clones carry no state worth keeping.

### Seeded cluster objects

Fixture evals seed objects through the CP-admin vantage and
delete them in-run. An interrupted run leaves them behind —
delete by name and verify `not found`:

- TLS expiry: Certificate `pz-probe-tls-<epoch>` and its secret
  in `kube-system`.
- Remote-write attribution: probe pod `pz-probe-attr-<epoch>`
  in `kube-system`.
- CronJob health and workload auth: the test CronJobs and
  marker/crash pods the fixture procedure names, in
  `kube-system`.

### Scratch dumps

JSON dumps fetched for offline runs (scrapes, routes,
certificates, series) live in the scratch or work dir. Remove
them with the dir; they are point-in-time reads, never state.

## Execution ledger

Track the work in the execution ledger: one entry per work item (gate, review
round, investigation phase, issue, or hypothesis check; one plain entry for a
single short action), marked complete only when the item's gate has passed and
the read-back confirms it, and marked skipped with a reason when the item does
not apply — the ledger is the execution record; status prose only reports
outcomes. When running under the Hermes harness, read `cpn-context`
for the ledger toolset.
