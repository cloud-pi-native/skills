---
name: cpn-test
description: Use when the target repo is the console-family monorepo and you run or interpret its test stack — unit, e2e, migration validation or the SonarQube gate — before pushing or on red CI.
license: Apache-2.0
metadata:
  version: 1.0.2
---

# Routines de test console

Une routine par couche ; chaque routine pointe vers la référence qui
porte le détail. Ne re-dérive pas une commande : exécute celle qui
suit, puis lis le diagnostic dans la référence nommée.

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

## Ordre par défaut

1. Lint + type : `pnpm lint && pnpm --filter @cpn-console/client type-check`
   (racine du dépôt ; `pnpm lint:ts` ne lance pas le compilateur TS).
2. Unit : `pnpm test` (Vitest).
3. e2e : deux tours — Vitest `*.e2e-spec.ts` (backend, cf
   routine dédiée) et Playwright (UI, cf routine dédiée).
4. Migration : cf routine dédiée plus bas.
5. Qualité : analyse SonarQube (0 nouvelles issues) via
   `gh pr checks`.

## Routine e2e (backend)

Build des paquets internes avant tout
(`pnpm --filter @cpn-console/shared --filter @cpn-console/logger run
build`), sinon `tsc`/`nest build` ne résolvent pas `@cpn-console/*`.
Détail complet — specs HTTP-level, régressions de contrat des
services externes, pièges connus — dans `cpn-dev`.

## Routine Playwright (UI)

La suite exige la stack CI et ses données seedées : `mise run docker:ci`,
jamais `docker:dev` (noms de conteneurs et ports partagés — arrêter
une stack dev avec `mise run docker:dev:clean` d'abord ; outils épinglés
à installer avec `mise install`, le Compose runner sélectionne la
configuration `ci` et les secrets fixtures tout seul). Lanceur unique de
la suite complète : `mise run docker:e2e-ci` puis
`mise run docker:e2e-ci:delete` même en cas d'échec. Une spec isolée se
diagnostique avec la stack CI séparée : `mise run docker:ci` puis
`mise -E ci run playwright:test -- e2e-tests/<spec>.spec.ts`, arrêt avec
`mise run docker:ci:clean`.
En CI, le job `job-playwright.yml` (4 shards) exige que la version
lockfile de `@playwright/test` égale `RUNNER_PLAYWRIGHT_VERSION` ;
toute montée de version se coordonne avec l'image du runner.

## Routine migration

Validation sur Postgres jetable avant toute ouverture de PR :
recette complète dans `cpn-dev`.

## Lecture des échecs

- Échec unit après merge de main : soupçonner un seed de rôle ou un
  masque de permission modifié — `cpn-dev` porte les masques et la
  table des seeds.
- Échec e2e de contrat : le service externe a changé de contrat, pas
  le test — vérifier le module `<outil>.constants.ts` avant de
  modifier la spec.
- CI rouge sur du non-testé : regarder `Check jobs status` d'abord,
  les étapes lint échouent avant les tests.

## File d'attente de merge (run manuel)

Le workflow `Merge Queue` (workflow-merge-queue.yml, id 243523481)
filtre par chemins puis lance le stack complet sur le merge group ;
pour un run diagnostique manuel, résout la branche head de la PR et
passe-la explicitement — le run vérifie cette ref, il n'enqueue pas
la PR et ne remplace pas les checks du merge group :

```
# target repo of the checkout
REPO=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
ref=$(gh pr view <n> --repo "$REPO" --json headRefName --jq .headRefName) &&
  gh workflow run workflow-merge-queue.yml -R "$REPO" --ref "$ref"
```

À utiliser pour `preview`/`built` après coup ou pour diagnostiquer les
checks d'une PR bloquée ; lire les résultats via `gh run watch`.
