---
name: cpn-keycloak-bitnami-migration
description: Use when migrating a socle Keycloak off the frozen Bitnami chart onto codecentric/keycloakx: chart port, 26.6→26.7 step, CNPG ownership handover, cutover, cleanup.
license: Apache-2.0
metadata:
  version: '1.0.0'
---

# Migration Keycloak — Bitnami (`keycloak`) → `keycloakx`

Runbook adapté aux mécanismes réels de `socle` : rendu Ansible/Jinja, ApplicationSet
ArgoCD partagé (auto-sync + prune codés en dur), secrets Vault/AVP, cluster CNPG géré
via un chart dépendance. Écrit après une migration réelle sur un environnement de hors-prod,
incident de production inclus. À suivre pas à pas — ne pas paralléliser les étapes 7/8,
c'est précisément ce qui a causé l'incident documenté en §7.

**Départ :** chart Bitnami figé — image `bitnamilegacy/keycloak`, marqueur
`global.security.allowInsecureImages: true`.
**Cible :** chart `codecentric/keycloakx` — image `quay.io/keycloak/keycloak`.
**Validé sur :** `26.1.3` → `26.6.4` → `26.7.2` (saut direct 26.1→26.7 impossible, voir §3).

Si le pattern Bitnami figé n'est pas confirmé sur l'environnement visé (vérifier
`repository: bitnamilegacy/keycloak` + `global.security.allowInsecureImages: true`
dans le values.yaml rendu de l'app `keycloak`), ce runbook ne s'applique pas tel quel
— le signaler à l'utilisateur avant de commencer.

## Quand l'utiliser

- Démarrer, reprendre ou relire la migration d'un Keycloak du socle depuis le chart Bitnami figé (`bitnamilegacy/keycloak`) vers `codecentric/keycloakx` (`quay.io/keycloak/keycloak`), sur n'importe quel environnement.
- Dès que « keycloak » et « bitnami » / « keycloakx » / « migration » apparaissent ensemble.
- Diagnostiquer un problème laissé par cette migration : mot de passe admin qui ne marche plus, job de post-configuration en `403` ou `invalid_grant`, Service `keycloak` introuvable, certificat de l'ancien hôte.

## Sections détaillées

Les numéros de section (§N) sont communs au skill. Les sections conditionnelles vivent dans `references/` :

| Sections | Fichier | À lire quand |
| --- | --- | --- |
| §7 (récupération) | `references/cnpg-recovery.md` | le `Cluster` CNPG a été pruné malgré la règle du §7 |
| §10-§12 | `references/post-cutover-cleanup.md` | pendant le nettoyage de la checklist du §9 : découplage `dsc.keycloak.*`, chemin Vault figé, RBAC du job |
| §13-§16, §18 | `references/admin-password.md` | avant un reset de mot de passe admin, un script `admin-tools/*.yaml` qui écrit dans Vault, ou sur `invalid_grant` / `403` |
| §17, §19 | `references/new-environment.md` | avant de démarrer sur un environnement sans aucune trace de keycloakx, ou sur une variable `dsc.*` indéfinie |
| §20, §22 | `references/render-pipeline.md` | avant le phasage du §21 ou avant de lancer `install-gitops.yaml` en production |

## 1. Pré-requis avant de commencer sur un nouvel environnement

- Vérifier que le legacy utilise bien `bitnamilegacy/keycloak` (chart Bitnami figé).
- Inventorier les extensions embarquées (providers/thèmes) : jars téléchargés par
  initContainer (portable) vs image custom (ne suit pas).
- Confirmer que la base est un `Cluster` CNPG dans le même namespace, via une
  dépendance de chart (pas le sous-chart PostgreSQL intégré à Bitnami).
- Relever le nombre de changesets Liquibase
  (`select count(*) from databasechangelog`) et le `kid` de signature réel avant de
  toucher à quoi que ce soit — c'est la seule façon de prouver après coup que rien
  n'a été perdu.
- Vérifier qu'un backup CNPG **récent et fonctionnel** existe
  (`kubectl get backup -n <ns>`), même si vous ne comptez pas vous en servir. Il vous
  sauvera si l'étape 7/8 tourne mal (voir §7).

## 2. Structure de fichiers à répliquer

Même arborescence que `templates/keycloak/`, avec une exception assumée :

```text
templates/keycloakx/
├── Chart.yaml.j2
├── templates/
│   ├── secret-admin.yaml.j2
│   ├── post-conf-job.yaml.j2       (gardé par un flag, ex: dsc.keycloakx.ansibleJobEnabled)
│   ├── secret-ansible.yaml.j2      (idem, nom de secret DISTINCT du legacy)
│   ├── users.yaml.j2               (même nom que le legacy — le pipeline saute
│   │                                 déjà ce fichier tant que celui du legacy existe,
│   │                                 reprise transparente automatique à l'étape 7)
│   └── service-compat.yaml.j2      (voir §5)
└── values/
    ├── 00-main.j2
    ├── 10-affinity.j2
    ├── 10-platform.j2
    ├── 10-registry.j2
    ├── 10-tls.j2
    ├── 100-cnpg.j2
    ├── 200-ansible-job.j2
    └── 300-dso-backup.j2
```

**Ne PAS créer `10-proxy.j2`.** Le rôle `combine`
(`roles/combine/tasks/main.yaml`) fusionne tous les fichiers de `values/` via
`combine(..., recursive=True, list_merge='append')`. Ça ne concatène que les vraies
**listes** YAML. Le chart Bitnami stocke ses env vars dans une liste native
(`extraEnvVars`), donc les splitter entre `00-main.j2` et `10-proxy.j2` fonctionne
(append). Le chart `keycloakx` stocke `extraEnv`/`extraEnvFrom`/`extraInitContainers`/
`extraVolumes`/`extraVolumeMounts` en **string brute** (bloc `|`) — un deuxième
fichier qui redéfinit la même clé **écrase** le premier au lieu de s'y ajouter. Tout
ce qui touche à ces clés doit rester dans un seul fichier.

## 3. Version applicative — ne jamais sauter directement vers 26.7.x

Bug upstream confirmé et largement reproduit :
[keycloak/keycloak#51304](https://github.com/keycloak/keycloak/issues/51304)
(`LazyInitializationException` dans `MigrateTo26_7_0.addOrganizationAdminRoles`).
Un saut direct `26.1.x`/`26.6.x` → `26.7.0`/`26.7.1`/`26.7.2` échoue systématiquement
au démarrage avec :

```text
ERROR: Cannot lazily initialize collection of role 'org.keycloak.models.jpa.entities.RealmEntity.components' ... (no session)
```

**Fix validé** : upgrade en deux temps.

1. `imageVersion: "26.6.4"` d'abord, laisser démarrer et migrer jusque-là.
2. Une fois confirmé sain, `imageVersion: "26.7.2"`.

Ne pas tenter le contournement SQL manuel documenté dans le thread GitHub — le saut en
deux étapes est largement plus simple et sans risque.

## 4. Différences de comportement du chart à anticiper (00-main.j2)

| Point | Bitnami | keycloakx | Conséquence |
| --- | --- | --- | --- |
| Entrypoint | wrapper intelligent, `command`/`args` vides OK | aucun défaut — `kc.sh` sans argument affiche l'aide et crash | Toujours fixer explicitement `command: [/opt/keycloak/bin/kc.sh]` + `args: [start]` |
| Providers custom | montage implicite via volume interne du chart | rien d'implicite | Déclarer `extraVolumes`/`extraVolumeMounts` soi-même, cible `/opt/keycloak/providers` (pas `/opt/bitnami/keycloak/providers`) |
| Anti-affinité | raccourci `podAntiAffinityPreset: soft` | pas de raccourci, seulement une clé `affinity` brute | Écrire le spec Kubernetes à la main (voir `10-affinity.j2`) — le défaut du chart est un anti-affinity **hard** (`requiredDuringScheduling`), plus strict que souhaité |
| Chemin ingress custom | `backend.service.name`/`port.name` imbriqué | `serviceName`/`servicePort` à plat sur chaque `path` | Vérifier contre le template source du chart avant d'écrire quoi que ce soit — une structure imbriquée façon Bitnami ne fait rien, silencieusement |
| Nom du Service | `<fullname>` nu | `<fullname>-http`, codé en dur, pas d'override values | Cf §5 |

## 5. Reprise du nom/host (étape "prod cutover") — le piège du Service renommé

Basculer `fullnameOverride` vers le nom de prod (ex. `keycloak`) déclenche deux
problèmes non documentés dans le runbook générique.

**a) Service applicatif renommé.** Le chart nomme toujours son Service
`<fullname>-http` (`templates/service-http.yaml`, en dur). Tout consommateur
in-cluster qui tapait `keycloak.<ns>.svc.cluster.local` (nom Bitnami) casse
(`ENOTFOUND`). Fix : un Service `ExternalName` de compatibilité temporaire
(`service-compat.yaml.j2`) qui alias `keycloak` → `keycloak-http`, le temps de
repointer les vrais consommateurs. Ne pas le laisser en place indéfiniment.

**b) Certificat cert-manager orphelin.** Quand l'Ingress change de nom d'objet
Kubernetes (conséquence du changement de `fullnameOverride`), cert-manager refuse de
mettre à jour l'ancien `Certificate` :
`certificate resource is not owned by this object. refusing to update non-owned certificate resource`.
Le `Secret` TLS continue de servir un certificat pour l'ancien hôte (host temporaire)
→ `net::ERR_CERT_AUTHORITY_INVALID` côté navigateur.

Fix :

```bash
kubectl delete secret <secretName> -n <ns>
kubectl annotate ingress <nomIngress> -n <ns> force-cert-resync="$(date +%s)" --overwrite
# attendre ~2min (propagation DNS-01), puis vérifier :
kubectl get certificate <secretName> -n <ns> -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}'
```

## 6. Piège de nesting Helm — `mode`/`recovery` du chart CNPG (`100-cnpg.j2`)

Notre dépendance CNPG s'appelle `cluster` (alias dans `Chart.yaml.j2`), et le chart
`cloudnative-pg/cluster` a lui-même un sous-objet interne également nommé `cluster:`
(pour `storage`/`initdb`/`postgresql`). Piège : `mode` et `recovery` sont **top-level**
dans les values du chart CNPG, PAS sous son propre `cluster:` imbriqué.

```yaml
# FAUX — ignoré silencieusement, retombe sur mode: standalone / initdb par défaut
cluster:
  cluster:
    mode: recovery
    recovery: {}

# CORRECT
cluster:
  mode: recovery       # sibling de `cluster.cluster`, pas dedans
  recovery: {}
  cluster:
    storage: {}
    initdb: {}
```

Toujours vérifier avec un `helm template` réel (pas juste relire le values.yaml) que
`bootstrap:` contient bien `recovery:` et non `initdb:` avant de synchroniser quoi que
ce soit sur un cluster de prod.

## 7. ⚠️ INCIDENT RÉEL — perte du `Cluster` CNPG pendant l'étape adoption

### Ce qui s'est passé

Le `keycloak` (legacy, Bitnami désactivé mais toujours possesseur inconditionnel de la
dépendance `cluster` — pas de `condition:` dessus tant qu'il existe) a pruné le
`Cluster` CNPG au moment où `keycloakx` a brièvement revendiqué la même ressource
(`cluster.enabled: true` synchronisé puis annulé dans la foulée, sans confirmer que
rien n'avait déjà été poussé entre les deux). Séquence probable :

1. `keycloakx` synchronise, pose son tracking-id ArgoCD sur le `Cluster`
2. `keycloak` (toujours `automated: {prune: true}`) fait son sync automatique
   suivant, voit que le `Cluster` ne porte plus son tracking-id → le considère comme
   du drift → prune
3. `Cluster` supprimé → PVC cascade-supprimés

`preserveResourcesOnDeletion: true` (posé sur l'ApplicationSet) protège contre la
suppression de l'`Application` elle-même, **pas** contre un prune normal déclenché
par une autre app qui croit ne plus posséder la ressource.

**⚠️ Deuxième occurrence confirmée (environnement de formation)** : même
résultat (Cluster + pods supprimés), déclenché cette fois par le simple retrait de
l'entrée `keycloak` de `envs.yaml` **seul** — sans double revendication de
`cluster.enabled`, sans que `keycloakx` n'ait jamais touché la ressource. Donc
`preserveResourcesOnDeletion: true` ne protège fiablement **ni** contre le
scénario de double revendication, **ni** contre une suppression d'app isolée.
Ne traiter ce mécanisme comme une garantie dans aucun des deux cas.

### Règle à respecter absolument sur les prochains environnements

Ne jamais faire cohabiter, même une fraction de sync, deux apps qui déclarent la même
ressource `Cluster`/`Cluster`-like avec des tracking-id différents pendant que l'une
des deux a encore `automated: {prune: true}` actif.

**Backup manuel obligatoire avant l'étape 7, sans exception** — pas une précaution
optionnelle, une étape du runbook :

```bash
kubectl cnpg backup pg-cluster-keycloak -n <ns> --backup-name pre-step7-manual-backup
# ou, si le plugin cnpg n'est pas installé :
kubectl apply -f - <<'EOF'
apiVersion: postgresql.cnpg.io/v1
kind: Backup
metadata:
  name: pre-step7-manual-backup
  namespace: <ns>
spec:
  cluster:
    name: pg-cluster-keycloak
  method: barmanObjectStore
EOF
# attendre .status.phase == completed avant de continuer
```

Ordre strict, chaque étape confirmée en vivant sur le cluster avant de passer à la
suivante — pas seulement "corrigé dans le code source" :

1. Backup manuel (ci-dessus), attendre `completed`
2. Retirer l'entrée app `keycloak` de `envs.yaml`
3. Régénérer, pousser, attendre et vérifier via `kubectl` **immédiatement** (pas
   d'attente) que l'`Application` `keycloak` a disparu et que le `Cluster` (avec
   ses pods) existe toujours
4. Seulement à ce moment-là, basculer `cluster.enabled: true` sur `keycloakx`

Si un flip de `cluster.enabled` a été fait puis annulé dans le code source : vérifier
explicitement (`kubectl get events`, tracking-id du `Cluster`) qu'il n'a jamais été
synchronisé, avant de considérer que "revenir en arrière dans le fichier" suffit.

**Si l'utilisateur signale un risque sur cette étape avant de l'exécuter, ne pas
avancer avant qu'il soit explicitement levé — même si l'analyse technique du
moment suggère qu'il est infondé.** C'est exactement ce qui a permis à la
deuxième occurrence de se produire : un avertissement explicite de l'utilisateur
écarté sur la base d'une hypothèse non vérifiée.

### Récupération

Si l'incident se reproduit malgré tout : lire `references/cnpg-recovery.md` (restauration `mode: recovery`, chemins barman distincts, resynchronisation du mot de passe applicatif) avant toute autre action.

## 8. Le pont temporaire dans `template.yml`

`keycloakx` n'a pas de champ CRD `dsc.keycloakx.cnpg.*` (pas dans le schéma). Toute
surcharge client posée sur `dsc.keycloak.cnpg.values` (ex. désactivation du header de
chiffrement S3 pour un provider qui ne le supporte pas) doit être répercutée
manuellement dans `roles/gitops/rendering-apps-files/tasks/template.yml` via une
branche dédiée `app_name == 'keycloakx'` qui lit `dsc.keycloak.cnpg.values` — pas
`dsc.keycloakx.cnpg.values`. Cette branche est temporaire : elle doit être retirée en
même temps que le bloc `keycloak:` de `config.yaml`/`releases.yaml`, lors du nettoyage
final (une fois toutes les valeurs portées sur `dsc.keycloakx.*` propres).

Avant de basculer `cluster.enabled: true`, toujours diffé le rendu réel (pas juste les
fichiers `.j2` source) entre les deux charts :

```bash
diff <(helm template x keycloak  -f keycloak/values.yaml)  ...cluster.yaml
diff <(helm template x keycloakx -f keycloakx/values.yaml --set cluster.enabled=true) ...cluster.yaml
```

Une divergence sur un champ de `backup.barmanObjectStore.*` (chiffrement, etc.) qui ne
saute pas aux yeux dans le diff `.j2` source peut très bien venir d'une surcharge
client posée uniquement sur le CR live — invisible dans le repo.

## 9. Checklist de clôture (étape 7-8 terminée)

- `keycloak` (legacy) retiré de `envs.yaml`
- Bloc `keycloak:` de `config.yaml`/`releases.yaml` — NE PAS supprimer tant que
  `keycloakx` référence encore `dsc.keycloak.*` (storage size, wal size,
  cnpg.imageName, pluginDownloadUrl, repoSocle...). Le découplage complet vers
  `dsc.keycloakx.*` est un nettoyage séparé, non-bloquant, à faire sans pression.
  Voir §10 pour le périmètre réel (bien plus large qu'il n'y paraît) et le piège
  du `subDomain` qui peut diverger entre environnements.
- Branche `keycloakx` dans `template.yml` (§8) retirée seulement après ce découplage
  complet
- `templates/keycloak/` (dossier chart legacy) supprimé du repo, ainsi que
  `roles/gitops/post-install/keycloak/` et `post-install/keycloak.yaml` (le
  post-install legacy — vérifier qu'un équivalent `keycloakx` existe déjà avant de
  supprimer, voir §11)
- Alias `service-compat.yaml.j2` (§5) retiré une fois tous les consommateurs
  in-cluster repointés vers `<fullname>-http` — **décision distincte** du
  découplage `dsc.keycloak.*` (§10) : ça change une valeur résolue en prod
  (le hostname interne), alors que le découplage bien fait ne change aucune valeur.
  Ne faire les deux dans le même passage que si l'objectif explicite est le cutover
  complet, pas juste la parité de code.
- Vérification finale : `kid`, changesets, âge/restarts des pods CNPG comparés point
  par point à l'état pré-migration
- RBAC `post-conf-job.yaml.j2` : `resourceNames` du Role pointe bien vers
  `keycloakx-admin-secret`, pas `keycloak` (voir §12)
- Mot de passe admin bootstrap : le lookup qui le génère est-il idempotent
  (relit Vault avant de regénérer) ? Sinon chaque déploiement complet le casse à
  nouveau (voir §14) — c'est le bug qui a fait perdre le plus de temps sur les deux
  environnements migrés à ce jour.

## 21. Phasage réel : par commit dans le repo GitOps rendu, pas par tag ansible

Pour retrouver la discipline "une étape à la fois, vérifiée avant la suivante" malgré
le constat du §20 (mettre `installEnabled: false` empêche même le rendu des fichiers
du chart — inutile pour relire son contenu), le levier qui marche est le **commit
sélectif** dans le clone local du repo GitOps rendu :

1. Rendre tout localement (`ansible-playbook install-gitops.yaml`, avec
   `GITOPS_REPO_PATH` pointé sur le clone local du dépôt GitOps de l’environnement — le
   retrouver via `kubectl get dsc <name> -o jsonpath='{.spec.global.gitOps.repo.url}'` si
   pas déjà cloné). **Le rendu est lancé par l'utilisateur** : il exige `VAULT_INFRA_TOKEN`,
   ne jamais le demander ni l'afficher — même règle que `cpn-gitlab-upgrade` et
   `cpn-sonarqube-upgrade`. Rien n'est encore vivant, tout est dans le clone local.
2. **Phase 1** : committer/pousser uniquement les fichiers du chart
   (`envs/<dsc_name>/apps/keycloakx/*`) — **sans** le fichier `{{ dsc_name }}.json`
   (celui que le générateur `matrix` surveille, voir §20). Le chart atterrit dans le
   repo, relisable par un tiers, sans que ArgoCD ne matricie quoi que ce soit.
3. Vérifier que rien n'a été créé côté cluster (`kubectl get application -n
   <argocd-ns>` — si visible depuis ce contexte, sinon se fier à l'absence de
   nouveaux pods/Ingress).
4. **Phase 2**, séparée et explicite : committer/pousser le `{{ dsc_name }}.json`
   (et le reste du rendu si pas déjà fait). **C'est ce push précis, et lui seul, qui
   fait apparaître la nouvelle Application ArgoCD et déclenche le déploiement réel.**
   Backup CNPG manuel obligatoire avant cette phase (même logique que le "backup
   manuel obligatoire avant l'étape 7" du §7 — toute création de ressource nouvelle
   sur un environnement de production mérite ce filet, pas seulement l'adoption du
   `Cluster`).

## Pitfalls

- **Deux apps qui revendiquent le même `Cluster` CNPG**, ou le simple retrait de l'entrée `keycloak` de `envs.yaml`, ont pruné la base deux fois (§7). `preserveResourcesOnDeletion: true` ne protège de rien ici : backup manuel puis ordre strict, vérifié en live à chaque étape.
- **Saut direct vers 26.7.x** : échec systématique au démarrage (keycloak/keycloak#51304). Toujours passer par 26.6.4 (§3).
- **Clés `extra*` du chart keycloakx en string brute** : un second fichier de values écrase le premier au lieu de s'y ajouter. Ne pas créer `10-proxy.j2` (§2).
- **`mode`/`recovery` sous `cluster.cluster`** : ignorés silencieusement, le cluster repart en `initdb`. Ils sont au niveau du chart CNPG (§6), vérifier par `helm template`.
- **Service renommé `<fullname>-http`** et certificat cert-manager orphelin à la bascule du nom (§5).
- **Le mot de passe admin bootstrap se régénère à chaque déploiement complet** tant que le lookup n'est pas idempotent : le bug qui a coûté le plus de temps (§14, `references/admin-password.md`).
- **Un avertissement de risque de l'utilisateur sur l'étape d'adoption** n'est levé que par lui, jamais par une analyse technique du moment (§7).

## See also

- `references/cloud-pi-native.md` — org scope and conventions assumed
  throughout this skill; read first.
- `cpn-maintenance` — the generic upgrade train (issue, rollback target,
  post-merge validation) this runbook plugs into.
- `cpn-gitlab-upgrade`, `cpn-sonarqube-upgrade` — the other socle component
  runbooks, same render → GitOps commit → Argo sync loop.
