# Découplage post-bascule : `dsc.keycloak.*`, chemin Vault, RBAC (§10-§12)

> **En production, une personne lance toutes les commandes de ce runbook** et
> pousse le commit GitOps ; l'agent prépare la feuille de route et lit les
> résultats rapportés (`SKILL.md`, « En production, une personne exécute »).

> Les numéros de section (§N) sont communs à tout le skill : la table « Sections détaillées » de `keycloak-bitnami.md` indique le fichier qui porte chaque section.

À lire pendant le nettoyage qui suit la bascule (checklist du §9) : repointer `dsc.keycloak.*` vers `dsc.keycloakx.*`, corriger les chemins Vault figés et le RBAC du job de post-configuration.

- §10 — Le vrai périmètre du découplage
- §11 — Chemin Vault figé
- §12 — RBAC `post-conf-job.yaml.j2`

## 10. Le vrai périmètre du découplage `dsc.keycloak.*` → `dsc.keycloakx.*`

Bien plus large que "quelques champs CNPG". Grep de référence pour trouver tout le
périmètre sur un environnement donné :

```bash
grep -rln "dsc\.keycloak\." . --include="*.j2" --include="*.yml" --include="*.yaml" \
  | grep -v "dsc\.keycloakx\.\|dsc\.keycloakInfra\."
```

Sur les deux migrations faites à ce jour, ça touche ~25-35 fichiers : admin-tools
(reset password, unlock user, get-credentials, get-versions, pgrestore),
post-install (harbor, vault, pgdump), templates de rendu (console, observability,
sonarqube, awx, harbor, kyverno ×2, global, tests), vault-secrets, et
`roles/socle-config/tasks/{envs,main}.yaml`. Pour la plupart des champs
(`namespace`, `managementRealm`, `applicationRealm`, `pluginDownloadUrl`,
`providerDownloadUrl`, `repoSocle`, `cnpg.imageName`) la valeur est identique entre
`dsc.keycloak.*` et `dsc.keycloakx.*` (souvent copiée telle quelle lors de la mise en
parité CRD, §8) donc le repoint est un pur renommage sans effet sur le rendu.

**Sauf `subDomain` — vérifier au cas par cas, ne jamais supposer.** Sur
un environnement de hors-prod, `dsc.keycloak.subDomain` et `dsc.keycloakx.subDomain` valaient
tous les deux `"keycloak"` (repoint sûr). Sur l’environnement de formation, le legacy valait
`"keycloak"` mais `dsc.keycloakx.subDomain` valait encore `"keycloakx"` — un
placeholder pré-cutover jamais nettoyé, alors que `fullnameOverride`/l'Ingress de
prod étaient **déjà** pointés sur le nom `"keycloak"` en dur. Un repoint aveugle
vers `dsc.keycloakx.subDomain` aurait renommé le StatefulSet/Service vivant et cassé
tous les endpoints OIDC externes. Avant de repointer quoi que ce soit qui dérive de
`subDomain` (`fullnameOverride`, la formule `*_domain` dans `main.yaml`, les
hostnames internes `subDomain.namespace.svc.cluster.local`), comparer les deux
valeurs et, si `keycloakx` diverge, vérifier en live (`kubectl get statefulset -n
<ns>`, `kubectl get ingress -n <ns>`) quelle est la véritable identité de prod avant
de choisir : soit un littéral figé (avec commentaire expliquant pourquoi), soit
aligner `config.yaml`'s `keycloakx.subDomain` sur la réalité (changement de valeur
sûr — vérifier d'abord qu'aucun autre champ, ex. un label de sélection Velero dans
`300-dso-backup.j2`, n'en dépend pour une valeur *différente* et légitime).

Le chemin Vault souffre du même risque de staleness que les champs `dsc.*` — voir
§11, bug distinct et plus dangereux (données silencieusement figées, pas une erreur
de rendu).

## 11. Chemin Vault figé : `apps/keycloak/values` au lieu de `apps/keycloakx/values`

Le chemin KV où `vault-secrets` écrit est dérivé de `argocd_app` (`env/<name>/apps/
<argocd_app>/values`, voir `roles/gitops/vault-secrets/tasks/write.yml`). Dès que
l'entrée `envs.yaml` passe de `argocd_app: keycloak` à `argocd_app: keycloakx`, les
écritures se déplacent — mais tout template qui référence encore le chemin littéral
`apps/keycloak/values` (secrets admin, client OIDC, plugin/provider download,
argocd client id/secret dans grafana/sonarqube/console/vault/keycloakx lui-même)
continue de lire l'ancien chemin, **jamais réécrit après le switch**. Ça ne plante
pas — ça lit silencieusement une valeur figée à la date du cutover, jusqu'à ce
qu'une vraie rotation (reset manuel, §14) révèle l'incohérence via un login qui
échoue.

Grep de détection (à refaire sur tout nouvel environnement, séparément du grep §10
puisque `apps/keycloak/` n'est pas un pattern `dsc.keycloak.*`) :

```bash
grep -rn "apps/keycloak/values" . --include="*.j2" --include="*.yml" --include="*.yaml" \
  | grep -v "apps/keycloakx/\|apps/keycloakInfra/"
```

Fix : remplacer `apps/keycloak/values` par `apps/keycloakx/values` dans tous les
fichiers trouvés. Idem pour toute lecture directe de secret K8s legacy nommé
`keycloak` (Bitnami) plutôt que `keycloakx-admin-secret` — `roles/gitops/
vault-secrets/tasks/main.yaml` a eu ce bug (`kind: Secret, name: keycloak` mort
depuis le cutover), et `roles/gitops/vault-secrets/vars/keycloak-admin-password.yaml`
a eu le même bug côté `argocd_app: "keycloak"` littéral (vars file séparée, pas
touchée par un simple grep sur `dsc.keycloak.`).

## 12. RBAC `post-conf-job.yaml.j2` — `resourceNames` encore sur l'ancien secret

Le `Role` `keycloakx-secret-access-role` (créé par `post-conf-job.yaml.j2`, décrit
au §2) doit autoriser `get`/`list` sur le secret admin **réel** du chart keycloakx,
c'est-à-dire `keycloakx-admin-secret` (nom fixé par `secret-admin.yaml.j2`). Sur les
deux migrations faites à ce jour ce champ était resté à `resourceNames: ["keycloak"]`
— le nom du secret Bitnami, qui n'existe plus. Résultat : le job de post-install
plante en `403 Forbidden` **avant même** d'essayer de s'authentifier contre
Keycloak — un symptôme facile à confondre avec un problème de mot de passe (§14)
puisque la tâche suivante qui échoue s'appelle littéralement "Get Keycloak admin
password". Vérifier :

```bash
kubectl get role keycloakx-secret-access-role -n <ns> -o jsonpath='{.rules[1].resourceNames}'
# doit renvoyer ["keycloakx-admin-secret"], pas ["keycloak"]
```
