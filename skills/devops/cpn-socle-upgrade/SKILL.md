---
name: cpn-socle-upgrade
description: >-
  Use when upgrading a socle component: GitLab 18.x→19.x or 19.x bumps, Keycloak
  Bitnami→keycloakx or keycloakx versions, SonarQube, Grafana, through the socle
  render → GitOps → Argo CD loop.
version: 2.0.0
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
      - grafana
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

## Identifier le runbook — table de routage

| Composant / déclencheur | Référence |
| --- | --- |
| GitLab 18.11 → 19.x : PostgreSQL 16→17 CNPG, Redis→Valkey, MinIO→S3, paliers 19.2 / 19.5 | `references/gitlab-19.md` |
| GitLab 19.x courant : bump mineure ou patch, couple chart/opérateur, migrations | `references/gitlab.md` |
| Keycloak Bitnami figé → `keycloakx` : port de chart, CNPG, cutover, incidents | `references/keycloak-bitnami.md` |
| Keycloak `keycloakx` courant : mineure (26.7 → 26.8, scale à 0) ou patch, rendu, fenêtre, retour arrière | `references/keycloak.md` |
| SonarQube Community Build : `sonarqube.chartVersion`, pod en CrashLoopBackOff | `references/sonarqube.md` |
| Grafana / grafana-operator (`dso-grafana`) : version des instances, labels de cache, UID cardinality, Angular, recette | `references/grafana.md` |

Un environnement GitLab encore en 18.x passe par `gitlab-19.md` avant
`gitlab.md`. Un Keycloak encore sur le chart Bitnami passe par
`keycloak-bitnami.md` avant `keycloak.md`. Les sous-références conditionnelles du Keycloak sont indexées
dans la table « Sections détaillées » de `keycloak-bitnami.md`.

## En production, une personne exécute

La [doctrine IA n°2 de l'État](https://archives.numerique.gouv.fr/documents/301/Doctrine_IA_2.pdf)
(règle R9) interdit de connecter un agent à la production. Cette section
**prime sur toutes les références** : leurs commandes y sont lancées par une
personne, jamais par l'agent, même en lecture seule.

**Demander d'abord quel est l'environnement.** Est traité comme la production
tout environnement que l'utilisateur n'a pas explicitement classé hors
production, ou qui porte des données réelles de production. Le nom ne suffit
pas : pour « formation », poser la question.

L'agent ne lance donc sur la production aucun `kubectl`, `psql`, `helm`, appel
à Argo CD ou à Vault, et ne pousse pas dans son dépôt GitOps : l'auto-sync fait
de ce push un déploiement. Un accès disponible dans le shell n'est pas une
autorisation, et un accord donné dans la conversation ne lève pas la règle.

L'agent prépare, la personne exécute :

1. **Avant la fenêtre** : l'agent relit le diff du rendu, prépare le commit
   GitOps et une **feuille de route** pour toute la fenêtre, retour arrière
   compris. Chaque étape y donne la commande complète (contexte et namespace
   explicites), le résultat attendu, la condition d'arrêt et le retour arrière.
   Une valeur inconnue reste un `<placeholder>`, avec la commande qui la donne.
   Les étapes qui s'enchaînent en quelques secondes (pré-patch de l'opérateur
   GitLab) sont groupées dans un même bloc. Sans retour arrière éprouvé dans la
   référence, le dire et faire trancher l'utilisateur avant la fenêtre.
2. **Répétition** : ces blocs exacts sont déroulés hors production, puis
   corrigés. Une montée réussie avec d'autres commandes ne suffit pas.
3. **Pendant la fenêtre** : la personne exécute une étape et rapporte ce qui
   permet de décider (version, phase, compteurs), sans secret ni donnée
   d'utilisateur. L'agent compare au résultat attendu et donne l'étape
   suivante, ou l'arrêt.
4. **En incident** : même partage. L'agent propose un diagnostic et une
   commande, la personne décide et exécute.

Si la personne demande à l'agent d'exécuter lui-même : refuser en citant R9, et
donner la commande prête à copier.

## Règles communes — non négociables

- Commits conventionnels (`cpn-commit`), dans `socle` comme dans les dépôts GitOps rendus.
- **Le rendu (`ansible-playbook install-gitops.yaml`) est lancé par l'utilisateur** : il exige `VAULT_INFRA_TOKEN`, ne jamais le demander ni l'afficher.
- Le rendu réécrit d'autres apps : **ne commiter que le répertoire de l'app concernée**, `git checkout -- <autres apps>` et le signaler.
- Avancer **une étape à la fois** ; l'utilisateur synchronise Argo CD, vérifier le cluster réel après chaque sync — le manifest ne prouve rien.
- Hors production, vérifier `kubectl config current-context` avant toute commande et s'arrêter s'il désigne la production ; accès expiré → demander de se reconnecter.
- Backup CNPG récent en `completed` avant toute étape à risque, et cible de rollback relevée avant d'appliquer quoi que ce soit.

## Déroulement générique

1. Établir si l'environnement est la production : si oui, les étapes qui touchent le cluster, le push GitOps et les vérifications suivent « En production, une personne exécute ».
2. Choisir la version cible et ses paliers obligatoires — la référence composant fait foi.
3. Pré-checks lecture seule de la référence ; vérifier le backup CNPG.
4. Modifier le socle ou la DSC, rendu par l'utilisateur, vérifier le diff attendu avant tout commit.
5. Commit GitOps du seul répertoire de l'app, sync Argo CD par l'utilisateur.
6. Suivre la référence : jobs, ordre des opérations, scale-ups éventuels.
7. Vérification de la référence ; étape suivante seulement si elle est verte.

## Vérification

Chaque référence porte ses commandes de vérification. Après la montée :
l'état réel du cluster — la version que le runtime rapporte, jamais celle
déclarée — puis le train post-merge de `cpn-maintenance`. En production, la
personne lance ces commandes et rapporte leur résultat.

## See also

- `cpn-context` `references/cloud-pi-native.md` — org rules (language, commits,
  landing, access); read once per session.
- `cpn-maintenance` — the generic upgrade train (issue, rollback target,
  post-merge validation) this skill plugs into.
- `cpn-commit` — commit conventions.
- `cpn-doc` `references/record.md` — étape de clôture, à suivre après chaque montée :
  corriger la référence du composant là où la montée l'a démentie.
