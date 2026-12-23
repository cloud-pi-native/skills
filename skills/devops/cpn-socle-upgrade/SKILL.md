---
name: cpn-socle-upgrade
description:
  "Use when upgrading a socle component: GitLab 18.x→19.x or routine 19.x
  bumps, Keycloak Bitnami→keycloakx migration, SonarQube Community Build,
  through the socle render → GitOps → Argo CD loop."
version: 1.0.1
author: Automata
license: Apache-2.0
metadata:
  hermes:
    tags:
      - devops
      - upgrade
      - gitlab
      - keycloak
      - sonarqube
    related_skills:
      - cpn-maintenance
      - cpn-commit
platforms:
  - linux
  - macos
  - windows
---

# Upgrade d'un composant du socle

`cpn-socle-upgrade` est un skill base de connaissances : ce corps porte les
règles communes et l'index de routage, chaque runbook de composant vit dans
un fichier de `references/`. Identifier le composant dans la table, charger
sa référence et la suivre pas à pas.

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

## Identifier le runbook — table de routage

| Composant / déclencheur | Référence |
| --- | --- |
| GitLab 18.11 → 19.x : PostgreSQL 16→17 CNPG, Redis→Valkey, MinIO→S3, paliers 19.2 / 19.5 | `references/gitlab-19.md` |
| GitLab 19.x courant : bump mineure ou patch, couple chart/opérateur, migrations | `references/gitlab.md` |
| Keycloak Bitnami figé → `keycloakx` : port de chart, CNPG, cutover, incidents | `references/keycloak-bitnami.md` |
| SonarQube Community Build : `sonarqube.chartVersion`, pod en CrashLoopBackOff | `references/sonarqube.md` |

Un environnement GitLab encore en 18.x passe par `gitlab-19.md` avant
`gitlab.md`. Les sous-références conditionnelles du Keycloak sont indexées
dans la table « Sections détaillées » de `keycloak-bitnami.md`.

## Règles communes — non négociables

- Commits conventionnels (`cpn-commit`), dans `socle` comme dans les dépôts GitOps rendus.
- **Le rendu (`ansible-playbook install-gitops.yaml`) est lancé par l'utilisateur** : il exige `VAULT_INFRA_TOKEN`, ne jamais le demander ni l'afficher.
- Le rendu réécrit d'autres apps : **ne commiter que le répertoire de l'app concernée**, `git checkout -- <autres apps>` et le signaler.
- Avancer **une étape à la fois** ; l'utilisateur synchronise Argo CD, vérifier le cluster réel après chaque sync — le manifest ne prouve rien.
- Vérifier `kubectl config current-context` avant toute commande ; accès expiré → demander de se reconnecter.
- Backup CNPG récent en `completed` avant toute étape à risque, et cible de rollback relevée avant d'appliquer quoi que ce soit.

## Déroulement générique

1. Choisir la version cible et ses paliers obligatoires — la référence composant fait foi.
2. Pré-checks lecture seule de la référence ; vérifier le backup CNPG.
3. Modifier le socle ou la DSC, rendu par l'utilisateur, vérifier le diff attendu avant tout commit.
4. Commit GitOps du seul répertoire de l'app, sync Argo CD par l'utilisateur.
5. Suivre la référence : jobs, ordre des opérations, scale-ups éventuels.
6. Vérification de la référence ; étape suivante seulement si elle est verte.

## Vérification

Chaque référence porte ses commandes de vérification. Après la montée :
l'état réel du cluster — la version que le runtime rapporte, jamais celle
déclarée — puis le train post-merge de `cpn-maintenance`.

## See also

- `cpn-maintenance` — the generic upgrade train (issue, rollback target,
  post-merge validation) this skill plugs into.
- `cpn-commit` — commit conventions.
