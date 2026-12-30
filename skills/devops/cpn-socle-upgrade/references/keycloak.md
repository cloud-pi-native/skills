# Upgrade Keycloak `keycloakx` courant (socle)

> **En production, une personne lance toutes les commandes de ce runbook** et
> pousse le commit GitOps ; l'agent prépare la feuille de route et lit les
> résultats rapportés (`SKILL.md`, « En production, une personne exécute »).

Référence fonctionnelle : `docs/keycloakx.md` du dépôt
`cloud-pi-native/socle` (sauvegardes, montée, retour arrière, changements de
la 26.8). Ce runbook
ajoute le déroulé opérationnel et les incidents vus lors de la montée
26.7.2 → 26.8.3 (chart `keycloakx` 7.2.3 → 7.4.1) sur un hors-prod, la
formation et la prod.

## Quand l'utiliser

- Préparer, déployer, reprendre ou relire une montée de version du Keycloak
  `keycloakx` du socle (« upgrade keycloak », « montée keycloak 26.8 »,
  « bump keycloakx »).
- Un environnement encore sur le chart Bitnami figé passe d'abord par
  `keycloak-bitnami.md`.

## Règles spécifiques

Les règles communes sont dans le corps de `SKILL.md`. Ici :

- Namespace `dso-keycloak`, cluster CNPG `pg-cluster-keycloak`, StatefulSet
  nommé d'après `dsc.keycloakx.subDomain` (`keycloak` par défaut).
- **Une montée mineure (26.7 → 26.8) n'est jamais un rolling update** : le
  schéma de la base change, les pods de deux mineures ne cohabitent pas et
  aucun downgrade n'est possible. Le SSO est coupé pendant la migration.
- Un patch dans la même mineure (26.8.3 → 26.8.4) peut se faire en rolling :
  vérifier la note de mise à jour du chart et le guide de migration.
- Ordre : hors-prod (répétition complète) → formation → prod, un
  environnement validé par l'utilisateur avant le suivant.

## 1. Choisir la version

- Lire le guide de migration Keycloak de **chaque** patch entre la source et
  la cible, et la section « From chart < x.y » du README du chart
  `codecentric/keycloakx` : la version du chart fixe l'image.
- Ne pas s'arrêter sur un patch qui porte une CVE corrigée plus loin
  (exemple : la 26.8.2 garde CVE-2026-127227, corrigée en 26.8.3).
- Providers embarqués (FranceConnect, thème DSFR) : relever la version de
  Keycloak contre laquelle ils sont compilés ; les tester sur le hors-prod.
- Une fonctionnalité activée à la main et touchée par une CVE de la source
  (passkeys sans mot de passe pour CVE-2026-114461) : la désactiver jusqu'à
  la montée.

## 2. PR socle

- `roles/socle-config/files/releases.yaml` : `keycloakx.chartVersion`,
  `imageVersion` ; `versions.md` ; exemples de la CRD
  (`roles/socle-config/templates/crd-conf-dso.yaml`) et du README.
- Valeurs (`roles/gitops/rendering-apps-files/templates/keycloakx/values/`)
  selon les changements de la version : pour la 26.8,
  `KC_CACHE_EMBEDDED_NODE_NAME` depuis `metadata.name` dans `extraEnv`.
- Vérifier le chart rendu avant la PR :
  `helm template` sur la nouvelle version (image, variables, probes).
- Runbook de l'opération dans `docs/keycloakx.md` du socle.

## 3. Rendu par environnement

- Rendu depuis la branche de la PR socle, **sans patch local réservé à un
  autre environnement** (un patch CRD propre au hors-prod casse la prod).
- Ne garder que les hunks `keycloakx`. Écarter les autres apps et
  l'annotation `socleVersion` de la CRD et de la DSC ; les signaler.
- Conserver les épinglages propres à l'environnement (`cnpg.backupPath`,
  taille de PVC) : un hunk qui les remet par défaut est une régression.
- Comparer l'ingress admin rendu à l'ingress en place : un chemin
  `forbidden` (`/admin/`, `/realms/master/`) retiré à la main dans le dépôt
  GitOps réapparaît au rendu. Faire trancher l'utilisateur avant le commit.
- **Commit GitOps préparé, jamais poussé avant la fenêtre** : le push
  déclencherait un rolling entre mineures.

## 4. Pré-checks (lecture seule)

```sh
NS=dso-keycloak; CL=pg-cluster-keycloak
kubectl get cluster -n $NS $CL \
  -o jsonpath='{.status.phase} | {.spec.backup.barmanObjectStore.destinationPath} | lastBackup={.status.lastSuccessfulBackup}{"\n"}'
kubectl get cluster -n $NS $CL -o jsonpath='{.status.instancesStatus}{"\n"}'
kubectl get backups.postgresql.cnpg.io -n $NS --sort-by=.metadata.creationTimestamp | tail -3
kubectl get sts -n $NS
kubectl get dsc conf-dso -o jsonpath='{.spec.global.smtp}{"\n"}'
```

- Un backup CNPG resté en `started` bloque la file : le régler avant.
- Relever les réplicas CNPG en streaming : un réplica figé n'empêche pas la
  montée, mais il doit être signalé.
- `starttlsEnabled: true` : depuis la 26.8.1, STARTTLS est obligatoire, le
  relais SMTP doit l'annoncer.

## 5. Fenêtre

1. **Backups.** CNPG si une destination est configurée, et dump logique dans
   tous les cas :

   ```sh
   kubectl cnpg backup $CL -n $NS --backup-name pre-kc-<cible>-manual
   kubectl get backup -n $NS pre-kc-<cible>-manual -w   # completed
   PRIMARY=$(kubectl get cluster -n $NS $CL -o jsonpath='{.status.currentPrimary}')
   kubectl exec -n $NS "$PRIMARY" -c postgres -- pg_dump -U postgres -Fc -d keycloak > keycloak-pre.dump
   pg_restore -l keycloak-pre.dump | head
   ```

2. **Sync manuel sur HEAD.** L'ApplicationSet impose `automated.prune` sans
   `selfHeal` : Argo CD ne resynchronise pas une révision déjà synchronisée,
   mais si la dernière opération porte sur une révision plus ancienne que
   HEAD, le scale à 0 déclenche un auto-sync qui remet les réplicas.

   ```sh
   kubectl get application -n <argocd-ns> <app> \
     -o jsonpath='{.status.sync.revision} {.status.operationState.syncResult.revision}{"\n"}'
   ```

   Les deux doivent être égales. Sinon, sync sur HEAD, sans CLI `argocd` :

   ```sh
   kubectl patch application -n <argocd-ns> <app> --type merge -p \
     '{"operation":{"initiatedBy":{"username":"<login>"},"sync":{"revision":"<HEAD>","syncOptions":["ApplyOutOfSyncOnly=true","ServerSideApply=true"]}}}'
   ```

   Attendre la fin de l'opération, job de post-configuration compris.

3. **Arrêt complet.**

   ```sh
   kubectl scale sts -n $NS <sts> --replicas=0
   kubectl wait -n $NS --for=delete pod -l app.kubernetes.io/name=keycloakx --timeout=5m
   sleep 30
   kubectl get sts -n $NS <sts> -o jsonpath='{.spec.replicas}/{.status.replicas}{"\n"}'  # 0/0
   ```

   Réplicas remontés : reprendre l'étape 2.

4. **Push du commit GitOps**, refresh de l'app. Le premier pod migre la
   base (`Updating database`, `Migrating older model to 26.8.x`), les autres
   rejoignent le cluster un par un (`OrderedReady`).

   ```sh
   kubectl logs -n $NS <sts>-0 -f | grep -iE 'liquibase|migrat|started in|error'
   ```

## 6. Vérification

- Pods Ready, un seul cluster Infinispan : `ISPN000094` avec le bon nombre
  de membres.
- Job de post-configuration (`cpn-ansible-job`) en `Succeeded`.
- Issuer de `/realms/dso/.well-known/openid-configuration` inchangé.
- Ingress admin conforme à la décision de l'étape 3 (`503` si bloqué).
- Logs de la console sans erreur Keycloak (appels admin via `admin-cli`).
- Tests de l'utilisateur : SSO des outils et de la console, mail « mot de
  passe oublié », pages du thème, connexion admin avec OTP si un flow MFA
  admin existe, IdP externe s'il y en a un.

## 7. Retour arrière

Keycloak reste à 0 pendant toute la restauration : un pod de la nouvelle
mineure redémarrerait la migration.

- Dump logique, dans une base recréée vide :

  ```sh
  kubectl exec -n $NS "$PRIMARY" -c postgres -- psql -U postgres -v ON_ERROR_STOP=1 \
    -c 'DROP DATABASE keycloak WITH (FORCE)' -c 'CREATE DATABASE keycloak OWNER keycloak'
  kubectl exec -i -n $NS "$PRIMARY" -c postgres -- \
    pg_restore -U postgres -d keycloak --no-owner --role=keycloak < keycloak-pre.dump
  ```

  Ne pas restaurer par-dessus avec `--clean` : les tables ajoutées par la
  nouvelle mineure ne sont pas dans le dump. Elles restent, et leurs clés
  étrangères font échouer la restauration. Vérifier le dump
  (`pg_restore -l`) avant le `DROP`, et zéro erreur après la restauration.
- Ou recovery CNPG sur le backup manuel, avec un
  `dsc.keycloakx.cnpg.backupPath` distinct de l'ancienne archive
  (`cnpg-recovery.md`).
- Puis push du revert GitOps (ancien chart et ancienne image), sync, et
  validation du SSO avant toute autre opération.

## 8. Changements 26.7 → 26.8

| Version | Changement | Effet socle |
| --- | --- | --- |
| chart 7.4.0 | schéma modifié, pas de rolling entre mineures | scale à 0 |
| chart 7.4.x | probe de démarrage `/health/started`, readiness même sans métriques | vérifier Ready |
| 26.8.0 | nom de nœud Infinispan aléatoire | `KC_CACHE_EMBEDDED_NODE_NAME` = nom du pod |
| 26.8.1 | STARTTLS obligatoire quand activé | relais SMTP à vérifier |
| 26.8.2 | API admin : scope `kc-admin-api` requis (sinon 401) | `admin-cli` le reçoit ; un client admin personnalisé non |
| 26.8.3 | SPI d'authentification modifiés, note `display` | tester providers et thème |

## Durées observées (26.7.2 → 26.8.3, 3 réplicas)

- Environ 3 min par pod au démarrage ; SSO coupé de 1 min 30 à quelques
  minutes selon l'environnement.
- Job de post-configuration : de 1 à 10 min, relancé à chaque sync.

## Pitfalls

- Le scale à 0 annulé dans la minute par Argo CD : la dernière opération de
  sync portait sur une révision antérieure à HEAD. Étape 5.2 avant tout
  scale.
- `kubectl --context <ctx> cnpg backup …` échoue (« flags cannot be placed
  before plugin name ») : placer `--context` après la sous-commande.
- Des erreurs JGroups « graceful close » pendant l'arrêt et le redémarrage
  sont bénignes ; une erreur Liquibase ne l'est pas.
- Une réouverture temporaire de `/admin` se referme par un sync Argo CD, pas
  par un minuteur sur le poste : un poste en veille ne referme rien.
- Le rendu remet à la valeur de la DSC tout ce qui a été changé à la main
  dans le dépôt GitOps : relire chaque hunk.
