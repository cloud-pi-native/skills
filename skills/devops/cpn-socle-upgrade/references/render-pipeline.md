# Ce que le rendu déclenche vraiment (§20, §22)

> **En production, une personne lance toutes les commandes de ce runbook** et
> pousse le commit GitOps ; l'agent prépare la feuille de route et lit les
> résultats rapportés (`SKILL.md`, « En production, une personne exécute »).

> Les numéros de section (§N) sont communs à tout le skill : la table « Sections détaillées » de `keycloak-bitnami.md` indique le fichier qui porte chaque section.

À lire avant le phasage du §21, ou avant de lancer `install-gitops.yaml` (même partiellement via `--tags`) sur un environnement de production.

- §20 — Le vrai déclencheur Argo CD n'est pas le tag ansible utilisé
- §22 — `install-gitops.yaml` : ce que chaque rôle touche vraiment

## 20. Le vrai déclencheur ArgoCD n'est pas le tag ansible utilisé

Piège de raisonnement vécu en direct : croire qu'exécuter `install-gitops.yaml` avec
`--tags apps-files` (rendu des templates) puis, séparément, `--tags dso-app`
(régénération de `applicationSets/dso-appset-wave-{N}.yaml`) donnait une frontière de
sécurité entre "juste rendre" et "déclencher le déploiement". **Faux** — vérifié dans
`roles/gitops/dso-app/templates/dso-appset.yaml.j2` : l'`ApplicationSet` (une par
sync-wave, créée une seule fois) utilise un générateur `matrix` qui combine :

1. un générateur `git` qui surveille **`{{ dsc.global.gitOps.repo.path }}/envs/{{
   dsc_name }}/{{ dsc_name }}.json`** (généré par `generate_dsc_json.yml`, exécuté
   pendant `rendering-apps-files` — donc `--tags apps-files`, PAS `--tags dso-app`) ;
2. un générateur `list` qui matrice sur `.apps` (le contenu de ce même JSON), filtré
   par `key: enabled, value: "true"` et `key: syncWave`.

Autrement dit : si une sync-wave donnée a déjà une app active (cas quasi certain pour
la wave du legacy `keycloak`), l'`ApplicationSet` de cette wave **existe déjà** et n'a
besoin d'aucune modification pour matricer une nouvelle Application dès que le JSON
surveillé liste la nouvelle app avec `enabled: true`. Le rôle `gitops/dso-app`
(régénération des fichiers `dso-appset-wave-*.yaml`) est donc souvent un no-op pour
l'ajout d'une app sur une wave existante — **le vrai déclencheur est le JSON produit
pendant le rendu des templates**, pas un rôle séparé qu'on pourrait mettre à l'écart
pour gagner en sécurité.

Conséquence pratique : le split par tag ansible ne protège de rien. La seule vraie
frontière de sécurité est **le commit/push vers le repo GitOps rendu**
(le dépôt GitOps de l’environnement, celui que `dsc.global.gitOps.repo.url` désigne) — tant que rien
n'y est poussé, aucun rendu local n'a d'effet, quel que soit le tag utilisé pour le
produire.

## 22. `install-gitops.yaml` — ce que chaque rôle touche vraiment

Avant de lancer ce playbook (même partiellement via `--tags`) sur un environnement de
production, savoir ce qu'il fait réellement (rôles sans tag `never` = exécutés par
défaut) :

| Rôle | Tag | Effet réel |
| --- | --- | --- |
| `gitops/local-config` | `always` | Lit `GITOPS_REPO_PATH`, aucun effet cluster |
| `socle-config` | `always` | Calcule `dsc` (merge config.yaml + CR live, §17), lecture seule |
| `check-prerequisite` | `always` | Vérifications non-bloquantes (`ignore_errors: true`) |
| `kyverno`/`cloudnativepg`/`cert-manager` | `never` | **Ne tournent PAS par défaut** - besoin de `--tags` explicite |
| `infra/keycloak-infra`, `infra/vault-infra`, `infra/argocd-infra` | spécifique, conditionnel | Généralement `installEnabled: false` sur les environnements DSO classiques - à vérifier, pas à supposer |
| `gitops/vault-secrets` | `vault-secrets` (pas `never`) | **Tourne par défaut.** Écrit dans Vault pour TOUTES les apps `installEnabled`, pas seulement celle qu'on migre - déjà le comportement normal de tout déploiement sur ce repo, pas un risque nouveau introduit par la migration keycloak |
| `gitops/rendering-apps-files` | `apps-files` (pas `never`) | **Tourne par défaut.** Rend les templates + génère `{{ dsc_name }}.json` (voir §20) |
| `gitops/watchpoint` | conditionnel (`watchpointEnabled`) | Génère un message d'info, pas de mutation |
| `gitops/dso-app` | pas de tag `never` | **Tourne par défaut.** Régénère les fichiers `dso-appset-wave-*.yaml` - souvent un no-op pour une app sur une wave déjà existante (§20) |

Le fait que `vault-secrets` touche toutes les apps (pas seulement keycloakx) n'est PAS
une raison de paniquer ou de vouloir absolument le scoper — c'est le comportement
attendu de ce playbook sur ce repo depuis toujours. La vraie vigilance porte sur la
phase 2 du §21 (le commit/push du JSON), pas sur quels rôles ansible tournent.
