---
name: cpn-recette
description: >-
  Use when preparing, running or closing a Socle acceptance campaign (recette):
  test identities, project names, evidence per case, field pitfalls and
  cleanup, for an operator without admin rights.
license: Apache-2.0
metadata:
  version: 0.2.0
---

# Campagnes de recette Socle

Permettre à un opérateur **sans droits d'administration** de dérouler une
campagne de recette sur un environnement Socle hors production.

Le [référentiel de campagne](https://github.com/cloud-pi-native/console/blob/main/docs/recette/referentiel-campagne-de-recette.md)
fait foi : cycle, scénarios `REC-01` à `REC-07`, données et preuves attendues
par service. Le lire d'abord. Ce skill n'en recopie rien et
ajoute ce que le terrain a appris.

## Frontière

- Ce dépôt est public : noms d'hôte, SHA déployés, digests et anomalies d'une
  campagne vont dans le
  [compte-rendu](https://github.com/cloud-pi-native/console/blob/main/docs/recette/modele-compte-rendu-campagne-de-recette.md),
  joint à l'issue de qualification, jamais dans le skill ni dans un commit.
- Tests automatisés de la console : `cpn-test`. Issues : `cpn-issue`.

## Avant de commencer

1. **Trois comptes de test**, sans droits d'administration dans la console :
   propriétaire du projet, futur membre, compte hors projet. Jamais le compte
   d'une personne réelle. Sans eux, `REC-01` est bloqué : s'arrêter et le dire.
2. **Accès** à la console, GitLab, Argo CD, Harbor et SonarQube de
   l'environnement visé.
3. **Noms** : la console n'accepte que des minuscules et des chiffres, sans
   tiret, 20 caractères au plus pour un projet et 11 pour un environnement. Le
   format `rec-<version>-<date>-<slug>` du référentiel y est donc refusé.
   Nommer le projet `rec<AAAAMMJJ><campagne>r<cas>`, par exemple
   `rec2026010101r02`, et noter le scénario dans sa description.
4. **Pré-vol**, avec une preuve par point :
   - version de la console réellement déployée : lien Argo CD, SHA GitOps et
     `imageID` des pods ;
   - santé de la chaîne : Nexus, Harbor, GitLab ;
   - noms de projet et comptes réservés, aucun résidu d'une campagne passée.

## Pendant la campagne

- Suivre les scénarios dans l'ordre du référentiel, une preuve par étape.
- `REC-01` : tester les droits du futur membre avant l'attribution du rôle,
  après l'attribution, puis après la révocation. Tester aussi le refus pour le
  compte hors projet.
- `REC-02` : les dépôts de formation bougent. Relever le SHA de chacun. Pour
  `.gitlab-ci-dso.yml`, suivre le README de
  [formation-cpin-repo-applicatif](https://github.com/cloud-pi-native/formation-cpin-repo-applicatif),
  sans en réécrire un ici.
- `REC-03` à `REC-06` : fixtures dans
  [socle-recette-app](https://github.com/cloud-pi-native/socle-recette-app) et
  [socle-recette-infra](https://github.com/cloud-pi-native/socle-recette-infra).

## Pitfalls

- `values-demo.yaml` va dans le dépôt `deploiement`, pas dans
  `repo-applicatif`.
- `ingress` est à la racine des values, pas sous `image`.
- Dans la console, le chemin du fichier de values est relatif au chart Helm.
- Pull anonyme refusé pendant la CI : s'authentifier au registre dans le job qui
  tire l'image. Un `docker login` fait dans un autre job ne se transmet pas.
- Le scan Trivy se lit dans Harbor, pas dans le pipeline GitLab.
- Une correction à la main dans un service tiers fausse la recette : tracer la
  cause, corriger la console ou la fixture, puis rejouer le scénario.

## Clôture

1. Marquer chaque scénario `réussi` ou `échoué`. Sans preuve, il reste ouvert.
2. Consigner remarques et anomalies dans le compte-rendu.
3. Supprimer depuis la console les projets de la campagne, et eux seuls, dans
   l'ordre inverse, puis vérifier leur absence dans chaque service.
4. Résumer pour l'équipe : constats et actions proposées. La mise en production
   reste une décision humaine.
5. Suivre `cpn-doc` `references/record.md` : corriger la page que la campagne a
   démentie, ajouter ici le piège rencontré, et finir le résumé par la ligne
   `Consigné :`.

## See also

- `cpn-context` `references/cloud-pi-native.md` — org rules (language, commits,
  landing, access); read once per session.
- `cpn-project` — suivre la campagne sur le board Socle.
