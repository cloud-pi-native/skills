# Démarrer sur un nouvel environnement depuis `main` (§17, §19)

> **En production, une personne lance toutes les commandes de ce runbook** et
> pousse le commit GitOps ; l'agent prépare la feuille de route et lit les
> résultats rapportés (`SKILL.md`, « En production, une personne exécute »).

> Les numéros de section (§N) sont communs à tout le skill : la table « Sections détaillées » de `keycloak-bitnami.md` indique le fichier qui porte chaque section.

À lire avant de porter keycloakx sur un environnement qui n'en a encore aucune trace, ou pour diagnostiquer une variable `dsc.*` indéfinie au rendu.

- §17 — Le `dsc` effectif = defaults + CR live
- §19 — Démarrer sur un tout nouvel environnement, en partant de `main`

## 17. Le `dsc` effectif = defaults + CR live, pas le CR live seul

`socle-config/tasks/main.yaml` construit `dsc` en fusionnant (`combine(...,
recursive=True)`) `releases.yaml`, puis `config.yaml` (les deux lus depuis le repo
`socle`), puis le CR `DsoSocleConfig` live sur le cluster — le CR live a la
précédence par champ, mais tout champ absent du CR retombe silencieusement sur
`config.yaml`. **Ne pas paniquer si `kubectl get dsc <name> -o jsonpath='{.spec.
keycloakx}'` renvoie vide** : ça ne veut pas dire que `dsc.keycloakx.*` est cassé
dans le rendu, juste que rien n'a jamais surchargé ces champs sur ce CR précis — ils
viennent entièrement de `config.yaml`. Vérifié concrètement : `ansibleJobEnabled:
true` posé uniquement dans `config.yaml` (jamais sur le CR live) a bien produit un
`cpn-ansible-job.enabled: true` dans le rendu Helm final.

Corollaire utile pour diagnostiquer un `undefined variable` sur un champ `dsc.*` :
avant de soupçonner ce mécanisme de fusion, vérifier que le champ existe bien **dans
`config.yaml`** (la vraie source du défaut) — un champ manquant à la fois du CR et
de `config.yaml` plante bel et bien (cas vécu : `dsc.keycloakx.usersGitOpsEnabled`
absent des deux, alors que le bloc legacy `dsc.keycloak.usersGitOpsEnabled: false`
existait — la mise en parité CRD, §8, avait ajouté le champ au schéma sans lui
donner de valeur par défaut dans `config.yaml`).

## 19. Démarrer sur un tout nouvel environnement, en partant de `main`

Contrairement aux deux premières migrations (branches déjà en place, travail déjà
commencé), démarrer un troisième environnement **depuis `main`** (aucune trace de
keycloakx) est le cas le plus propre : `git checkout chore/migrate-keycloakx -- <paths>`
suffit pour porter les fichiers agnostiques de l'environnement (chart entier,
rôle `roles/gitops/post-install/keycloakx/`, `post-install/keycloakx.yaml`, script de
reset isolated-pod) — mais **la branche de référence est déjà en post-cutover**, donc
plusieurs fichiers copiés tels quels y contiennent des valeurs de PRODUCTION qui
casseraient tout sur un premier déploiement en parallèle. À vérifier et corriger
systématiquement avant de committer :

- **`values/100-cnpg.j2`** : la branche de référence y a le bootstrap `mode: recovery`
  de SON incident (§7), avec `enabled: true`. Ne JAMAIS copier tel quel — ça ferait
  immédiatement revendiquer la ressource `Cluster` CNPG partagée que `keycloak`
  (legacy) possède encore, le exact scénario de double-ownership du §7. Réécrire avec
  `enabled: false` (garder la sous-structure `cluster: {storage, postgresql, ...}`
  pour plus tard, mais sans bootstrap) et un commentaire renvoyant à ce paragraphe
  plutôt que de rédiger un nouveau roman à chaque fois.
- **`values/00-main.j2`** (`KC_HOSTNAME`, `ingress.rules[].host`) et **`values/10-tls.j2`**
  (TLS SAN) : la branche de référence pointe déjà sur le domaine de production
  (`jsonPath {.keycloak}`). Grep de détection :
  `grep -rn "jsonPath {\.keycloak}" roles/gitops/rendering-apps-files/templates/keycloakx/`
  — tout ce qui ressort doit passer sur `jsonPath {.keycloakx}` (domaine temporaire,
  voir §10) pour ce premier déploiement en parallèle. Sinon l'Ingress keycloakx
  revendique le même host que l'Ingress legacy déjà vivant, dès le premier rendu.
- **`values/200-ansible-job.j2`** : le `git clone -b <branche>` est codé en dur sur le
  nom de la branche de référence. Le repointer vers le nom de **cette** branche, sinon
  le job en cluster (une fois `ansibleJobEnabled` activé) testera le mauvais code.
- **`values/300-dso-backup.j2`** : utilise `dsc.keycloakx.subDomain` pour le nom du
  workload — laisser tel quel, c'est correct puisque ce champ va bien correspondre au
  `fullnameOverride` réel de CET environnement (contrairement au piège du §10 sur
  l’environnement de formation, où les deux avaient divergé).
- **Schéma CRD** (`crd-conf-dso.yaml`), **`config.yaml`**, **`releases.yaml`**,
  **`envs.yaml`** : rien n'existe encore sur `main` pour keycloakx (pas de bloc CRD, pas
  de config, pas d'entrée `envs.yaml`) — il faut porter les QUATRE, pas seulement
  `config.yaml`/`releases.yaml` comme sur les environnements qui avaient déjà une
  partie du travail. Insérer le bloc CRD keycloakx entre `keycloakInfra:` et
  `kyverno:` (mêmes voisins que dans la branche de référence). `main.yaml` a aussi
  besoin de sa propre entrée `keycloakx_domain` (absente si jamais ajoutée) et
  `envs.yaml` de la clé `keycloakx:` dans le bloc `domain:` global — sinon
  `jsonPath {.keycloakx}` (voir point précédent) ne résout à rien.
- **`config.yaml`** : `subDomain: keycloakx` (temporaire, pas `keycloak`),
  `replicas: 1` (ne sert pas encore de trafic), `ansibleJobEnabled: false`
  (provisioning différé), `postgresPvcSize`/`postgresWalPvcSize` alignés sur la
  taille réelle des PVC live (`kubectl get pvc -n <ns>` — inerte tant que
  `cluster.enabled: false`, mais à avoir juste pour plus tard).
- **`releases.yaml`** : `imageVersion: "26.6.4"` (palier obligatoire, §3) — **jamais**
  `26.7.x` directement dès qu'il existe un historique Liquibase réel derrière (ce qui
  est systématiquement le cas puisque keycloakx se connecte à la même base que le
  legacy).
- Porter aussi de façon proactive le fix mot de passe idempotent (§14, la tâche
  `community.hashi_vault.vault_kv2_get` dans `main.yaml` + le fallback dans
  `envs.yaml`) — inutile de laisser un troisième environnement redécouvrir ce bug.

Avant toute autre chose : relever `kid` et nombre de changesets Liquibase (§1) —
facilement manqué quand on se concentre sur le code. Commandes qui marchent en
pratique (testées sur un environnement où l'image officielle a bien `curl`, à
revérifier par image puisque §13 documente le cas inverse) :

```bash
# Nombre de changesets (dans le pod Postgres, pas Keycloak)
kubectl exec -n <ns> <primary-pg-pod> -c postgres -- \
  psql -U postgres -d keycloak -c "select count(*) from databasechangelog;"

# kid de signature actif (endpoint public, aucune authentification requise)
kubectl exec -n <ns> <keycloak-pod> -c keycloak -- \
  curl -sk http://localhost:8080/realms/master/protocol/openid-connect/certs
# -> chercher l'entrée avec "use":"sig" (pas "use":"enc") pour le kid de signature
```
