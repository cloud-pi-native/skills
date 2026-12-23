# Cloud-pi-native Refinement Conventions

Load when refining an issue in a cloud-pi-native repo — the generic loop
in SKILL.md is unchanged; these are the org overrides.

- Target repo: any `cloud-pi-native` repo — resolve it from the task or
  the checkout (`gh repo view --json nameWithOwner --jq .nameWithOwner`);
  `console` is the most-worked one.
- Artifact language is **French only** — comments and convergence summaries;
  never import the upstream catalog templates or headings into a thread
  of the target repo.
- Run every `gh` command against the target repo: `--repo "$REPO"`.
- `research` fan-out: one `delegate_task` child per independent fact — never
  bundle several questions into a single `goal`. Isolate each child on a
  `research/<name>` branch (via `cpn-async`) when the repo is touched;
  read-only, post only the conclusion as a comment, never edit product code.
- Suggested fan-out shape (French):

```python
delegate_task(
    tasks=[
        {
            "goal": "Rechercher <fait> : source autoritative pour <question>. "
            "Read-only ; poster la conclusion en commentaire (pas de "
            "trouvaille ni de liste de Références) ; n'éditer aucun code.",
            "context": "Issue <N> dans le dépôt cible ; "
            "isole sur branche "
            "research/<name> si dépôt touché.",
            "toolsets": ["web", "terminal"],
        },
    ]
)
```

- Routing: open with `cpn-issue`, RFC surface `cpn-discussion` (before the
  problem is statable), solver `cpn-pr` (links back via `Refs:`), metadata
  via `cpn-triage` once converged.
