# Upgrade Grafana et grafana-operator (socle)

> **En production, une personne lance toutes les commandes de ce runbook** et
> pousse le commit GitOps ; l'agent prépare la feuille de route et lit les
> résultats rapportés (`SKILL.md`, « En production, une personne exécute »).

Chart `dso-grafana` du dépôt `cloud-pi-native/helm-charts` : il embarque
`grafana-operator` et crée une instance `Grafana` par projet et par
environnement (dashboards, data sources Prometheus, Loki, Alertmanager et
cardinality). Ce runbook vient de la montée Grafana 10.4.3 → 13.3.4 et
grafana-operator 5.10.0 → 5.26.0 (`dso-grafana` 1.8.1 → 2.0.0,
`cloud-pi-native/socle#1192`), répétée sur un hors-prod.

## Quand l'utiliser

- Préparer, recetter, déployer ou relire une montée de version de Grafana
  ou de grafana-operator dans le socle (« upgrade grafana », « montée
  grafana 13 », « bump grafana-operator », « dso-grafana 2.x »).
- Une instance bloquée en `Failed at stage service account` après une
  montée de l'opérateur : section 6 et Pitfalls.

## Règles spécifiques

Les règles communes sont dans le corps de `SKILL.md`. Ici :

- Namespace `dso-grafana` : l'opérateur, les CR `Grafana`,
  `GrafanaDashboard`, `GrafanaDatasource`, `GrafanaFolder`, et les objets
  des instances. Les CR des projets viennent de la console et de leur dépôt
  `infra-observability`, pas du socle.
- L'application Argo CD `<cluster>-dso-grafana` (Argo d'exploitation,
  namespace `infra-argo`) est générée par l'application
  `<cluster>-dso-observability`, en `selfHeal` : **un patch direct de
  l'application est annulé**, tout passe par le dépôt GitOps.
- **L'opérateur ne met jamais à jour seul une instance existante** :
  `spec.version` est figé à la création. La version vient de la value
  `grafana.version` du chart (≥ 2.0.0), alimentée par
  `dsc.grafana.imageVersion`.
- Base des instances en `emptyDir`, tout est provisionné par CR : rien à
  sauvegarder, un redémarrage recrée la base. Ce qui a été créé à la main
  dans l'UI est perdu à chaque redémarrage, montée ou non.
- Toutes les instances redémarrent à la sync : prévenir les projets.
- Ordre : hors-prod (recette complète) → formation → prod, un environnement
  validé par l'utilisateur avant le suivant.

## 1. Choisir les versions

- Opérateur : lire les notes de version de **chaque** mineure entre la
  source et la cible. Relever en particulier les changements de cache
  (`enforceCacheLabels`), de CRD et de valeurs du chart.
- Grafana : prendre le dernier patch de la mineure visée, ces patchs
  portent surtout des CVE (13.3.1 → 13.3.4 : 11 CVE). Vérifier le tag
  `docker.io/grafana/grafana:<version>`. Une version plus récente que celle
  testée par l'opérateur (son défaut) reste possible : repli par
  `dsc.grafana.imageVersion`.
- Plugins des data sources du chart (`marcusolsson-json-datasource`,
  `marcusolsson-treemap-panel`) : prendre une version compatible avec la
  cible (React 19 à partir de Grafana 13).

## 2. Changements cassants connus (5.10 → 5.26, Grafana 10 → 13)

| Version | Changement | Effet socle |
| --- | --- | --- |
| opérateur 5.13 | liste des plugins triée | en dessous : boucle de rollouts (Pitfalls) |
| opérateur 5.21 | chart OCI sans préfixe `v` ; CRD dans un sous-chart | dépendance `5.26.0` ; Argo applique les CRD (`ServerSideApply=true`) |
| opérateur 5.22 | `enforceCacheLabels: safe` par défaut | **bloquant** : objets des instances créés avant ignorés, section 6 |
| opérateur 5.23 | défaut Grafana 13, instances existantes non montées | value `grafana.version` obligatoire |
| opérateur 5.25 | Grafana 10 et Kubernetes 1.33 dépréciés | quitter Grafana 10 |
| Grafana 12 | UID de data source ≤ 40 caractères, refus strict | `cardinality-<tenant id>` (43) → `card-<tenant>` (36) ; le nom ne change pas |
| Grafana 12 | Angular supprimé | `graph`, `table-old` convertis ; plugins Angular refusés au démarrage |
| Grafana 13 | React 19 | plugins à monter (`json-datasource` ≥ 1.4, `treemap-panel` ≥ 2.1) |
| Grafana 13 | unified storage | rien à migrer (`emptyDir`) |
| Grafana 13 | `GF_INSTALL_PLUGINS` déprécié | simple warning, l'opérateur l'utilise encore |

Le plugin JSON API (`marcusolsson-json-datasource`) est déprécié, fin de
support le 1er février 2027. Des projets utilisent la data source
cardinality : ne pas la supprimer. La migration vers Infinity est suivie à
part (`cloud-pi-native/socle#1298`).

## 3. PR helm-charts puis PR socle

- `charts/dso-grafana` : dépendance `grafana-operator`, `version` du chart
  (majeure si les instances changent de majeure Grafana), value
  `grafana.version`, templates touchés (UID, plugins), README régénéré avec
  la même version de `helm-docs` que `main`.
- Rebaser sur `main` avant la review : ne rien perdre des PR mergées entre
  temps (exemple : la whitelist `GrafanaFolder` de l'AppProject des
  projets).
- `helm template` avec un projet complet dans les values (`envs.<env>.groups`
  et `envs.<env>.tenants` en map), sinon aucune instance n'est rendue :

  ```sh
  helm dependency build charts/dso-grafana
  helm template t charts/dso-grafana --include-crds -f values-test.yaml \
    | grep -E "kind: CustomResourceDefinition|^  version:|uid: card|GrafanaFolder"
  ```

- PR socle : `roles/socle-config/files/releases.yaml`
  (`grafana.imageVersion`, `grafana.chartVersion`), `versions.md`,
  description de la CRD DSC, et le branchement `version:
  "{{ dsc.grafana.imageVersion }}"` dans les values du rendu
  (`roles/gitops/rendering-apps-files/templates/observability/values/`).
  Elle attend la publication du chart.

## 4. Recette hors-prod avant publication

Le chart n'est pas encore publié : pointer l'application sur la branche git
de la PR helm-charts, dans le dépôt GitOps du hors-prod, par un commit
**temporaire** à revenir dès la publication :

```yaml
# gitops/envs/conf-dso/apps/observability/templates/grafana-app.yaml
  - repoURL: https://github.com/cloud-pi-native/helm-charts.git
    path: charts/dso-grafana
    targetRevision: <branche de la PR>
```

Préparer un dashboard de test **avant** la montée, sur l'instance d'un
projet de test dont le tenant a des données, et valider qu'il s'affiche en
version source (connexion OIDC de l'utilisateur : la data source cardinality
relaie son jeton, un compte admin local ne voit rien) :

- panels sur la data source cardinality avec l'ancien UID en dur ;
- panels Angular natifs (`graph`, `table-old`) ;
- panels de plugins Angular (`grafana-piechart-panel`,
  `natel-discrete-panel`, `grafana-singlestat-panel`,
  `grafana-polystat-panel` 1.x).

En opérateur < 5.13, les plugins déclarés dans ce dashboard doivent
reprendre **toute** la liste, plugins de la data source en tête, sinon
l'instance boucle (Pitfalls). Le dashboard est appliqué hors GitOps : le
labelliser (`dso/test=…`) et le supprimer après la recette.

## 5. Pré-checks (lecture seule)

```sh
NS=dso-grafana
kubectl -n $NS get grafana -o custom-columns=V:.status.version,STAGE:.status.stage,S:.status.stageStatus --no-headers | sort | uniq -c
kubectl -n $NS get grafanadashboard,grafanadatasource,grafanafolder -o json \
  | jq -r '.items[] | select(any(.status.conditions[]?; .status=="False")) | .kind+"/"+.metadata.name'
kubectl get crd | grep -c grafana.integreatly.org
# objets des instances sans le label de cache de l'opérateur (section 6)
for k in serviceaccounts deployments services ingresses configmaps secrets; do
  kubectl -n $NS get $k -o json | jq -r --arg k $k '.items[]
    | select(any(.metadata.ownerReferences[]?; .kind=="Grafana"))
    | select(.metadata.labels["app.kubernetes.io/managed-by"] != "grafana-operator")
    | "\($k)/\(.metadata.name)"'
done | tee grafana-unlabeled.txt | cut -d/ -f1 | sort | uniq -c
```

Relever l'état de départ (nombre d'instances, CR en échec) : la
vérification compare à ces chiffres. Attendu en 5.10 : 5 objets par
instance sans label (ServiceAccount, Deployment, Service, Ingress,
ConfigMap des plugins).

## 6. Fenêtre

1. **Labels de cache**, si l'opérateur cible est ≥ 5.22 et que la liste de
   la section 5 n'est pas vide. Sans eux, chaque instance échoue en
   `Failed at stage service account` (`serviceaccounts "<x>-grafana-sa"
   already exists`) : l'opérateur ne voit pas ces objets dans son cache et
   tente de les recréer.

   ```sh
   kubectl -n $NS label --overwrite $(cat grafana-unlabeled.txt) \
     app.kubernetes.io/managed-by=grafana-operator
   ```

   Ne labelliser que les objets dont une ownerReference est une CR
   `Grafana`. Le faire avant la sync évite le blocage ; après, ajouter un
   `kubectl -n $NS rollout restart deploy/<release>-grafana-operator`.

2. **Commit GitOps** (rendu, ou commit temporaire de la section 4), push,
   refresh de l'application parente `<cluster>-dso-observability`.
3. **Sync** de `<cluster>-dso-grafana`. Ordre observé : CRD (un premier
   essai peut tomber en timeout du contrôleur et repartir seul) → opérateur
   → `spec.version` des CR `Grafana` → redémarrage de toutes les instances.
   Compter 10 à 15 min pour une vingtaine d'instances.

## 7. Vérification

```sh
kubectl -n $NS get deploy -o jsonpath='{range .items[*]}{.spec.template.spec.containers[0].image}{"\n"}{end}' | sort | uniq -c
kubectl -n $NS get grafana -o custom-columns=V:.status.version,STAGE:.status.stage,S:.status.stageStatus,MSG:.status.lastMessage --no-headers | sort | uniq -c
kubectl -n $NS get grafanadashboard,grafanadatasource,grafanafolder -o json \
  | jq -r '.items[] | select(any(.status.conditions[]?; .status=="False")) | .kind+"/"+.metadata.name'
kubectl -n $NS get grafanadatasource -o json \
  | jq -r '.items[] | select(.metadata.name|test("cardinality")) | .spec.datasource.uid' | cut -c1-5 | sort | uniq -c
```

- Toutes les instances à la version cible, `complete` / `success`.
- Aucune CR en échec, même nombre que l'état de départ.
- Application Argo CD `Synced` / `Healthy`.
- Dashboard de test, par l'utilisateur : panels cardinality sur l'ancien
  UID en « data source not found », `graph` et `table-old` convertis en
  `timeseries` et `table`, plugins Angular en erreur ; connexion OIDC et
  rôles Admin / Editor / Viewer.
- Logs d'une instance : `Refusing to initialize plugin because it's using
  Angular` pour chaque plugin Angular, rien d'autre en erreur.

## 8. Retour arrière

Aucune donnée à restaurer (`emptyDir`) : revenir à l'ancien chart et à
l'ancienne `spec.version` dans le dépôt GitOps, sync. Les CRD de la cible
restent et sont compatibles avec l'ancien opérateur tant que leurs nouveaux
champs ne sont pas utilisés. Les labels de la section 6 sont sans effet sur
l'ancien opérateur.

## Pitfalls

- `Failed at stage service account` sur toutes les instances après la
  montée de l'opérateur : labels de cache manquants, section 6.1.
- Opérateur < 5.13 : des plugins déclarés à la fois sur un
  `GrafanaDashboard` et sur une `GrafanaDatasource` font alterner l'ordre de
  `GF_INSTALL_PLUGINS` entre les deux contrôleurs. Chaque passage relance un
  rollout et des dizaines de pods sont créés puis détruits. Retirer les
  plugins du dashboard pour arrêter, puis déclarer la liste complète en
  commençant par ceux de la data source. Diagnostic : comparer les
  `spec.template` des ReplicaSets qui alternent.
- Data source JSON API : un `urlPath` sans `/` initial est collé à l'UID
  (`…/proxy/uid/<uid>label_names`) et Grafana répond 404 « data source not
  found ».
- `singlestat` natif n'existe plus en Grafana 10.4 (« Panel plugin not
  found ») : ce n'est pas un cas Angular à tester, utiliser le plugin
  `grafana-singlestat-panel`.
- Application en `Unknown` / `ComparisonError` « failed to get git client »
  sur le dépôt `observability.git` du GitLab de l'environnement : GitLab
  répond 502 pendant la sauvegarde nocturne (webservice à 0). Attendre la
  fin de la sauvegarde, les instances ne sont pas touchées.
- Le compte admin local d'une instance ne valide pas les data sources en
  `oauthPassThru` (« failed to find token ») : la preuve que les données
  remontent vient d'une session OIDC de l'utilisateur.
