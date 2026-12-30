# Récupération après perte du `Cluster` CNPG (§7)

> **En production, une personne lance toutes les commandes de ce runbook** et
> pousse le commit GitOps ; l'agent prépare la feuille de route et lit les
> résultats rapportés (`SKILL.md`, « En production, une personne exécute »).

> Les numéros de section (§N) sont communs à tout le skill : la table « Sections détaillées » de `keycloak-bitnami.md` indique le fichier qui porte chaque section.

À lire uniquement si l'incident du §7 (prune du `Cluster` CNPG pendant l'adoption) s'est produit malgré la règle et le backup manuel obligatoire.

## Récupération (si l'incident se reproduit malgré tout)

1. Vérifier que les `Backup` CR (et les données S3 sous-jacentes) ont survécu —
   indépendantes du cycle de vie du `Cluster`/PVC : `kubectl get backup -n <ns>`
2. Bootstrap `mode: recovery` / `method: object_store` (voir §6), en pointant
   `recovery.destinationPath` vers le chemin S3 existant, `clusterName` = nom
   d'origine du cluster (`serverName` barman).
3. `backups.destinationPath` (futurs backups) doit être un chemin **différent** de
   `recovery.destinationPath` — sinon `barman-cloud-check-wal-archive` échoue avec
   `Expected empty archive` (CNPG refuse d'archiver dans un chemin qui contient déjà
   l'historique d'un autre cluster/de la restauration). Ne jamais utiliser
   l'annotation de contournement `cnpg.io/skipEmptyWalArchiveCheck` — documentée par
   CNPG comme pouvant causer une perte de données sévère.
4. Une fois le `Cluster` recréé : le mot de passe applicatif ne correspond plus.
   CNPG régénère un secret (`<cluster>-app`) avec un mot de passe aléatoire neuf au
   moment de la (re)création, alors que la base restaurée contient le mot de passe
   d'origine (celui du moment du backup). Resynchroniser :

   ```bash
   PW=$(kubectl get secret <cluster>-app -n <ns> -o jsonpath='{.data.password}' | base64 -d)
   kubectl exec -n <ns> <pod-primaire> -c postgres -- \
     psql -U postgres -d <db> -c "ALTER USER <user> WITH PASSWORD '${PW}';"
   ```

5. Redémarrer le pod applicatif (`kubectl delete pod <app>-0`) — les variables
   d'environnement sourcées via `secretKeyRef` ne se rechargent pas à chaud dans un
   conteneur déjà démarré, même si le secret change.
6. Vérifier : `kid` de signature identique à avant l'incident, nombre de changesets
   Liquibase identique (pas régressé).
