# Mot de passe admin, scripts admin-tools et écritures Vault (§13-§16, §18)

> **En production, une personne lance toutes les commandes de ce runbook** et
> pousse le commit GitOps ; l'agent prépare la feuille de route et lit les
> résultats rapportés (`SKILL.md`, « En production, une personne exécute »).

> Les numéros de section (§N) sont communs à tout le skill : la table « Sections détaillées » de `keycloak-bitnami.md` indique le fichier qui porte chaque section.

À lire avant tout reset ou déblocage d'un compte admin, avant de lancer un script `admin-tools/*.yaml` qui écrit dans Vault, ou sur un `invalid_grant` / `403` du job de post-configuration.

## Sommaire

- §13 — Récupération de mot de passe sur l'image officielle : deux pièges distincts
- §14 — Le mot de passe admin bootstrap se régénère à chaque déploiement complet
- §15 — `post_conf_job` / `post_vault_update` / `gitops_local_repo`
- §16 — `hvac` manquant en local → écriture Vault potentiellement destructive
- §18 — Après une écriture Vault manuelle, Argo CD peut servir un rendu en cache

## 13. Récupération de mot de passe sur l'image officielle : deux pièges distincts

Les scripts admin-tools de reset/unlock (`kc.sh bootstrap-admin user ...` via
`kubernetes.core.k8s_exec`) ont deux bugs séparés sur l'image officielle
`quay.io/keycloak/keycloak`, faciles à confondre :

**a) `kc.sh` pas dans le `PATH`.** Contrairement à l'image Bitnami, `/opt/keycloak/
bin` n'est pas sur le `PATH` (l'image n'a même pas `which`). Toute commande
`kc.sh ...` échoue avec `kc.sh: command not found`. Fix : toujours l'appeler par
chemin complet, `/opt/keycloak/bin/kc.sh`.

**b) `kc.sh bootstrap-admin` entre en conflit de port si exécuté via `kubectl exec`
dans une réplique déjà en vie.** Cette sous-commande boot le runtime Quarkus complet
(listeners HTTP/management) avant de créer l'utilisateur et de quitter. Exécutée via
`k8s_exec` **dans** un pod `keycloak-N` déjà démarré, elle partage le même network
namespace que le processus déjà en écoute → conflit de port ("port already in use").
Le symptôme n'apparaît qu'à l'usage (le fix `kc.sh` du point (a) seul ne suffit pas)
et ne peut pas se corriger en restant dans le même pod. Fix : lancer
`bootstrap-admin` comme son propre Pod jetable (network namespace isolé, donc aucun
conflit possible même sur les mêmes numéros de port), en clonant le spec du
conteneur "keycloak" depuis le StatefulSet vivant (image, env, securityContext —
via `kubernetes.core.k8s_info` sur le StatefulSet, pas en dupliquant le spec à la
main) et en forçant `KC_CACHE: local` pour ne jamais rejoindre le cluster
Infinispan/JGroups des répliques vivantes. Voir
`admin-tools/keycloak-admin-password-reset-isolated-pod.yaml` sur
`chore/migrate-keycloakx` pour l'implémentation de référence. Le pod temporaire doit
utiliser un nom d'utilisateur unique par run (`tmpadm-<timestamp>`, pas `tmpadm` en
dur) — `bootstrap-admin` ne fait qu'ajouter, pas d'upsert, donc un run interrompu
avant son propre nettoyage laisse un `tmpadm` orphelin qui fait échouer tous les
runs suivants avec `user with username exists`.

Le label pod à utiliser pour retrouver la réplique vivante (scripts qui font encore
du `k8s_exec` classique, ex. `keycloak-user-unlock.yaml`) est
`app.kubernetes.io/name=keycloakx` — **pas** `keycloak`, même si le nom du
`StatefulSet`/`Pod` lui-même est littéralement `keycloak` (piège subDomain du §10 :
le label `app.kubernetes.io/name` vient du nom du chart, pas de `fullnameOverride`).
Vérifier en live avant de faire confiance à un script existant :
`kubectl get pod keycloak-0 -n <ns> -o jsonpath='{.metadata.labels}'`.

## 14. Le mot de passe admin bootstrap se régénère à chaque déploiement complet

**Le bug qui a coûté le plus de temps sur les deux migrations.** Keycloak ne lit son
mot de passe admin bootstrap (`KEYCLOAK_ADMIN_PASSWORD`) qu'une seule fois, au tout
premier boot — jamais relu ensuite par l'instance vivante. Mais `envs.yaml` le
génère via `lookup('ansible.builtin.password', '/dev/null', length=24, ...)` : le
chemin `/dev/null` désactive le cache normal de ce lookup (généralement un fichier
qui rend le lookup idempotent d'un run à l'autre), et ce n'est pas un oubli — le job
qui exécute ce playbook tourne dans un pod éphémère sans disque persistant d'un run
à l'autre, donc un vrai fichier de cache n'aurait servi à rien de toute façon. Résultat :
chaque déploiement complet (pas les runs `post_conf_job` légers — ceux-là sautent
l'écriture, voir §15) génère un mot de passe **différent** et l'écrit dans Vault →
AVP → `keycloakx-admin-secret`, sans que ça corresponde jamais au mot de passe réel
de la base. Un reset manuel réussi (§13) se fait donc défaire au déploiement complet
suivant.

Symptôme en logs du job post-install : `invalid_grant: Invalid user credentials` sur
la tâche "Get Keycloak API token" — **pas** une erreur de variable non définie (ce
qui distingue ce bug d'un CR/`dsc` incomplet, voir §17). Le rôle keycloakx a un
fallback intégré (retry avec l'utilisateur `dsoadmin` si `admin` échoue) précisément
parce que ce drift de `admin` est un état "normal" attendu après le tout premier
boot — mais si `dsoadmin` échoue *aussi*, c'est que même le reset manuel n'a jamais
correctement resynchronisé Vault (voir §15 pour le bug qui cause exactement ça).

Fix appliqué (`roles/socle-config/tasks/main.yaml`, juste avant l'inclusion
d'`envs.yaml`) : lire la valeur Vault existante en premier
(`community.hashi_vault.vault_kv2_get` sur `apps/keycloakx/values`, guardé
`when: post_conf_job is not defined` comme `envs.yaml` lui-même), puis dans
`envs.yaml` faire retomber `adminPassword` sur cette valeur si elle existe, et ne
générer une nouvelle valeur aléatoire que si Vault n'a vraiment rien encore (premier
bootstrap, ou lecture en échec) :

```yaml
adminPassword: >-
  {{
    (((current_keycloakx_vault_values.secret | default({})).auth | default({})).adminPassword | default(''))
    or lookup('ansible.builtin.password', '/dev/null', length=24, chars=['ascii_letters', 'digits'])
  }}
```

Testé (hors cluster, via un playbook `set_fact` simulant les 3 cas : Vault a déjà
une valeur / la lecture Vault échoue / Vault a des données mais pas encore cette
clé) avant application — les trois retombent correctement.

**Ce fix rend les futurs déploiements idempotents, il ne corrige pas le mot de passe
déjà dérivé.** Un reset manuel (§13) reste nécessaire une fois pour resynchroniser
l'état courant.

**Le même anti-pattern (`lookup(..., '/dev/null', ...)` pour un mot de passe
bootstrap) existe pour au moins 4 autres apps dans `envs.yaml`** (awx,
`harborAdminPassword`, et deux autres) — jamais confirmé comme causant un problème
actif, mais même classe de bug latent. Pas corrigé à ce jour, hors périmètre de la
migration keycloak — à garder en tête si un symptôme similaire apparaît ailleurs.

## 15. `post_conf_job` / `post_vault_update` / `gitops_local_repo` — les pièges des scripts admin-tools

Trois pièges liés, qui se manifestent en cascade sur tout script `admin-tools/*.yaml`
qui importe le rôle `socle-config` en dehors du pipeline de rendu complet :

**a) `gitops_local_repo` non défini.** `socle-config/tasks/main.yaml` a des tâches
("Store CRD/dsc to local repository") qui écrivent dans le repo GitOps rendu, gardées
par `when: post_conf_job is not defined`. `gitops_local_repo` n'est jamais défini que
par le rôle `gitops/local-config` (lit `GITOPS_REPO_PATH`) — qu'un script
admin-tools autonome n'importe jamais. Sans `post_conf_job: true` explicite en tout
début de playbook, ces tâches se déclenchent et plantent avec `'gitops_local_repo'
is undefined`, avant même d'atteindre la logique métier du script. Tous les
playbooks `post-install/*.yaml` posent déjà ce flag ; les scripts `admin-tools/*.yaml`
plus anciens ne le faisaient pas systématiquement.

**b) `post_vault_update` oublié sur une écriture Vault volontaire.**
`vault-secrets/tasks/write.yml` n'écrit dans Vault que si
`post_conf_job is not defined or post_vault_update is defined`. Un script qui pose
`post_conf_job: true` (pour (a)) **et** qui a besoin d'écrire réellement dans Vault
(ex. un reset de mot de passe) doit aussi passer `post_vault_update: true` sur ce
role import précis, sinon l'écriture est silencieusement sautée ("skipping" dans les
logs) même quand `Compare vault values` détecte un vrai diff. Piège concret vécu :
deux copies quasi-identiques d'un même script de reset (`keycloak-admin-password-
reset.yaml` et sa variante `-isolated-pod.yaml`) ont divergé sur ce point précis lors
d'une copie — l'une avait le fix, l'autre pas, et rien dans les logs ne le signale
clairement (pas d'erreur, juste une tâche qui "skip").

**c) Ces deux flags rendent le patch K8s direct trompeur.** Ces scripts patchent
souvent le `Secret` K8s directement (immédiat, visible tout de suite) *et* tentent
d'écrire dans Vault (durable). Si (b) échoue silencieusement, le patch direct donne
l'impression que le reset a marché — jusqu'au prochain sync ArgoCD, qui re-rend le
`Secret` depuis Vault (annotation `avp.kubernetes.io/...`, chemin `<path:...>`) et
écrase le patch avec l'ancienne valeur. Toujours vérifier les DEUX (le `Secret` K8s
*et*, si possible, la valeur Vault elle-même) avant de déclarer un reset réussi — un
login qui marche juste après le run ne suffit pas à prouver que ça va tenir.

## 16. `hvac` manquant en local → écriture Vault potentiellement destructive

`community.hashi_vault.vault_kv2_get`/`vault_kv2_write` dépendent du package Python
`hvac`, absent par défaut d'une installation `ansible` locale (Homebrew, etc.) —
contrairement à l'image `ghcr.io/cloud-pi-native/git-ansible:1` utilisée par les
jobs en cluster, qui l'a. Si un script de reset est lancé **localement** (pas depuis
un job en cluster) sans `hvac` installé, la tâche "Retrieve current vault secret"
échoue silencieusement (`ignore_errors: true` + `no_log: true` masquent l'erreur
réelle — visible seulement en retirant `no_log` temporairement ou en inspectant
`result.msg` sans logger le body complet). `current_vault_values.secret` retombe
alors sur `{}` (vide) au lieu du contenu réel — et comme Vault KV v2 remplace tout
le blob de données à l'écriture (pas un patch partiel), une écriture qui suit dans
cet état **efface silencieusement** tout ce qui existait déjà à ce chemin (secrets
clients OIDC, URLs de plugins, etc.), pas seulement le champ qu'on voulait changer.

Avant tout run local d'un script qui écrit dans Vault : `python -m pip install hvac`
dans l'interpréteur Python utilisé par `ansible-playbook`
(`head -1 $(which ansible-playbook)` donne le chemin exact), **puis** vérifier que
la lecture réussit réellement (`failed: false`) et retourne les clés attendues
avant de laisser l'écriture se faire pour de vrai.

## 18. Après une écriture Vault manuelle, ArgoCD peut servir un rendu en cache

Le mécanisme de secours intégré à `write.yml` ("Argo application hard refresh and
sync", déclenché après une écriture Vault) est **désactivé par construction** dans
les scripts de reset admin-tools : `argo_infra_ns_check: {failed: true}` posé en dur
dans leurs `vars:` fait échouer la condition `not argo_infra_ns_check.failed` quoi
qu'il arrive. Conséquence observée en vivant sur l’environnement de formation : une écriture
Vault confirmée correcte (diff propre dans "Compare vault values", login `kcadm.sh`
réussi juste après) n'empêche pas le `Secret` `keycloakx-admin-secret` de continuer
à servir l'ancienne valeur au sync ArgoCD suivant — y compris après un déclenchement
manuel de sync. **Un "hard refresh" côté ArgoCD ne suffit pas forcément non plus** :
observé un cas où, même après un hard refresh explicite, le `Secret` en cluster
n'avait toujours pas bougé plusieurs dizaines de secondes après. À creuser sur la
prochaine migration (l'hypothèse la plus probable est un cache de rendu de
manifeste côté `repo-server`/plugin AVP qui n'est pas automatiquement invalidé par
un changement de contenu Vault seul, puisque rien côté Git n'a changé) — **ne pas
supposer qu'un mot de passe re-vérifié comme correct dans Vault est nécessairement
déjà appliqué en cluster** ; toujours revérifier le `Secret` K8s et retester un
login après toute action de sync/refresh, pas seulement après l'écriture Vault
elle-même.

Item de suivi pour la prochaine migration si ce point n'est toujours pas
élucidé : identifier comment forcer un rendu non mis en cache (au pire, un vrai
commit/no-op sur le repo `socle` pour changer la révision Git que ArgoCD observe,
ce qui invalide plus surement le cache que Vault seul).
