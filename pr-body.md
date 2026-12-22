## Pourquoi

La revue de #20 a relevé des constats à traiter avant le passage en ready : deux entrées « prod » contradictoires avec la chronologie prod du dépôt, trois recettes dupliquées quasi verbatim entre les deux skills GitLab, la règle du rendu utilisateur absente du §21 du skill Keycloak, et le `skill_name` manquant dans les quatre `evals.json`. Ce PR est empilé sur `feat/socle-upgrade-skills` et ne porte que ces corrections.

## Quoi

- `cpn-gitlab-upgrade` : « prod 09/12 » et « Prod 19.6.1→19.6.3 » relabelés hors-prod ; le record des durées du 10/12 retiré, `cpn-gitlab-19-upgrade` le détient déjà.
- `cpn-gitlab-19-upgrade` : §0 réduit aux checks spécifiques au passage PG major ; pré-patch opérateur, scale-up webservice/sidekiq et historique de compatibilité délégués à `cpn-gitlab-upgrade` §1.3, §3.1, §3.3 et §3.5 ; `pg-cluster-gitlab-1` remplacé par `$P`.
- `cpn-keycloak-bitnami-migration` : règle « rendu lancé par l'utilisateur, ne jamais demander ni afficher `VAULT_INFRA_TOKEN` » ajoutée au §21 pas 1 ; jsonpath du repo GitOps corrigé en `.repo.url`.
- Les quatre `evals.json` : ajout du `skill_name` racine, conforme aux 26 fichiers existants.
- `cpn-maintenance` : renvoi vers les quatre runbooks composants dans See also.

## Validation

- `python3 scripts/check-catalog.py` : OK, 31 skills, manifests consistants.
- `python3 -m unittest discover -s tests` : OK.
- Les quatre `evals.json` parsent avec leur `skill_name`.

## Suite

Une fois #20 fusionnée, ce PR sera re-ciblé sur `main` et rebasé. Le lien Development vers #19 est posé sur #20 via « Closes #19 ».
