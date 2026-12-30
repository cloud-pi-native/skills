# cpn-recette — Campagnes de recette Socle

> **Statut** : Proposition (à valider par l’équipe Socle)
> **Version** : 0.1.0
> **Dernière mise à jour** : 2026-12-30
> **Auteurs** : Stéphane Trébel (avec assistance LLM)
> **Épic associée** : [Épic Campagnes de Recette Socle](https://github.com/cloud-pi-native/skills/issues?q=label%3Aepic%2Frecette)

---

## 1. Contexte et périmètre

### Pourquoi ce skill ?
Ce skill capitalise sur les retours terrain des campagnes de recette menées sur les environnements Socle (ex: [#207](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207) pour `v10.0.0-rc.1` sur `mi-integration`).

**Objectif principal** :
Permettre à un opérateur **non-administrateur** d’exécuter une campagne de recette complète sur un environnement Socle (MI, PP, etc.) **sans assistance**, en suivant une méthode reproductible et documentée.

**Cibles typiques** :
- Environnements : `mi-integration`, `pp-recette`, etc.
- Composants testés : Console DSO, GitLab MI, Argo CD, Harbor, SonarQube.
- Public : Opérateurs de recette, équipes Socle, contributeurs Console.

---

## 2. Prérequis obligatoires

### 2.1 Identités de test
**⚠️ Bloquant si non résolu** (cf. [PREREQ-01 dans #207](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207))

- **3 comptes dédiés** (sans droits admin Console) :
  - `test-proprietaire` : Propriétaire du projet de test.
  - `test-futur-membre` : Membre à ajouter au projet pour tester les permissions.
  - `test-hors-projet` : Compte externe au projet pour tester le refus d’accès.

**À standardiser** :
- Créer un **jeu de données réutilisable** dans un dépôt dédié (ex: `socle-test-fixtures`).
- **Ne jamais utiliser de comptes réels** (risque de pollution des droits).

---

### 2.2 Noms de projets et conventions

**Convention de nommage** :
```
rec<YYYYMMDD><campaign-number>r<case-number>
```
Exemples :
- `rec2026122301r01` (REC-01 de la campagne 01 du 23/12/2026)
- `rec2026122301r02` (REC-02 de la même campagne)

**⚠️ Contrainte Console** (cf. [REM-02.2 dans #207](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207)) :
- **Pas de tirets (`-`)** dans les noms d’environnement ou de déploiement.
  - ❌ `rec-02` → **Erreur Console**
  - ✅ `rec02` → **Valide**

---

### 2.3 Dépôts de référence

#### Pour REC-01 (Espace de gestion des dossiers)
- **Modèles** :
  - [socle-recette-app](https://github.com/cloud-pi-native/socle-recette-app) (application de test)
  - [socle-recette-infra](https://github.com/cloud-pi-native/socle-recette-infra) (IaC)
  - [socle-recette-miroir-prive](https://github.com/cloud-pi-native/socle-recette-miroir-prive) (dépôt privé)

#### Pour REC-02 (Gestion des dossiers usagers)
- **Sources Formation** (à épingler sur des commits stables) :
  - [formation-cpin-gestion-projet](https://github.com/cloud-pi-native/formation-cpin-gestion-projet/tree/da8a6e4bd28771acb6ad9a5b90e9f138315e31ed)
  - [formation-cpin-repo-applicatif](https://github.com/cloud-pi-native/formation-cpin-repo-applicatif/tree/560a969487df7a13301f71726d2ac6603234abb0)
  - [formation-cpin-harbor-trivy](https://github.com/cloud-pi-native/formation-cpin-harbor-trivy/tree/a0da0e0354b7ea79673ef9182d12e75df9bb2a4f)
  - [formation-cpin-deploiement](https://github.com/cloud-pi-native/formation-cpin-deploiement/tree/298b97aa3817068eeb0e331962dc8461d8402b5b)

---

### 2.4 Accès aux outils

**Obligatoire** :
- Console DSO (ex: `console.integ.dso.interieur.rie.gouv.fr`)
- GitLab MI (ex: `gitlab.integ.dso.minint.fr`)
- Argo CD (ex: `gitops.integ.dso.minint.fr`)
- Harbor (ex: `registry.integ.dso.interieur.rie.gouv.fr`)
- SonarQube

**⚠️ Prérequis CI** (cf. [Feedback Service Team dans #207](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207)) :
- **Step `docker login` obligatoire** dans les pipelines GitLab MI pour contourner les restrictions de pull anonyme.
  **→ À intégrer dans les templates CI ou à documenter comme prérequis.**

---

## 3. Parcours type d’une campagne

### Phase 0 : Pré-vol (V-01, V-02, V-03)

| Étape | Action | Preuve attendue |
|-------|--------|------------------|
| V-01 | Vérifier la version Console déployée | Lien Argo CD + SHA GitOps + `imageID` des pods |
| V-02 | Vérifier la santé de la chaîne | Lien vers les statuts Nexus/Harbor/GitLab |
| V-03 | Réserver les noms de projets et identités | Liste des noms réservés + alias des comptes |

**Exemple** (cf. [#207](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207)) :
- Version Console : `v10.0.0-rc.1` (commit `b916f7d30aace19d184aae58ec2fb9b435472594`)
- `imageID` client : `sha256:797cd9def78faeff581c8f0549bc7103c37a100992ae26fc73bc74313afbeef8`
- `imageID` backend : `sha256:1f1703c13f6fd2d827aae7bc3ebc48d3c714e78e37d9872dc77e4a9934a108a3`

---

### Phase 1 : REC-01 (Espace de gestion des dossiers)

| Étape | Action | Preuve attendue |
|-------|--------|------------------|
| REC-01.1 | Créer le projet | Lien Console + état `OK` |
| REC-01.2 | Vérifier le propriétaire et les rôles | Capture Équipe/Rôles |
| REC-01.3 | Tester les droits avant attribution | Session `test-futur-membre` |
| REC-01.4 | Créer un rôle personnalisé | Capture Rôles |
| REC-01.5 | Tester les droits après attribution | Session `test-futur-membre` |
| REC-01.6 | Tester la révocation des rôles | Session `test-futur-membre` |
| REC-01.7 | Tester le refus hors projet | Session `test-hors-projet` |

**Critères de succès** :
- Provisionnement OK.
- Propriétaire vérifié.
- Attribution, révocation des rôles et refus hors projet conformes.

---

### Phase 2 : REC-02 (Gestion des dossiers usagers)

| Étape | Action | Preuve attendue |
|-------|--------|------------------|
| REC-02.1 | Créer le projet et vérifier le journal | Lien Console + capture Journal |
| REC-02.2 | Importer les 4 dépôts Formation | Lien GitLab MI + liste des dépôts |
| REC-02.3 | Préparer la CI (`.gitlab-ci-dso.yml`) | SHA du commit + chemin du fichier |
| REC-02.4 | Vérifier le pipeline et l’image | Lien GitLab CI + tag/digest de l’image |
| REC-02.5 | Vérifier le scan Trivy (côté Harbor) | Lien Harbor + résultat du scan |
| REC-02.6 | Préparer les values Helm | SHA du commit + chemin du fichier |
| REC-02.7 | Créer l’environnement et le déploiement | Lien Argo CD + état `Synced`/`Healthy` |
| REC-02.8 | Importer le chart Helm local | SHA du commit + chemin du chart |
| REC-02.9 | Corriger les values (si besoin) | SHA du commit + lien du fichier |
| REC-02.10 | Vérifier le déploiement final | Lien Argo CD + état `Synced`/`Healthy` |

**Critères de succès** :
- Pipeline terminé (build Maven, SonarQube, image publiée).
- Scan Trivy conforme (côté Harbor).
- Déploiement Helm `Synced` et `Healthy`.

**Pièges courants** (cf. [REM-02.1](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207) et [REM-02.3](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207)) :
- **Mauvais dépôt** : Vérifier que `values-demo.yml` est dans `deploiement` (pas dans `repo-applicatif`).
- **Structure des values** : `ingress` doit être à la **racine** du fichier, pas sous `image`.
- **Chemin du chart** : Dans la Console, le fichier de values est **relatif au chemin du chart Helm**.

---

## 4. Checklist de clôture

- Marquer les cas exécutés comme `réussi`/`échoué` avec **preuves** (liens ou captures).
- Consigner les **remarques (REM-*)** et **anomalies (ACC-*)** dans l’issue de campagne.
- Nettoyer les projets créés (ordre inverse : REC-07 → REC-01).
- **Synthèse pour l’équipe** :
  - Lister les feedbacks (ex: step `docker login`, scan Trivy côté Harbor).
  - Identifier les **actions d’amélioration** (ex: standardiser les identités de test).

---

## 5. Modèles et templates

### 5.1 Issue template
Réutiliser :
- [modele-issue-campagne-recette.md](https://github.com/cloud-pi-native/documentation-interne-socle/blob/main/team-org/modele-issue-campagne-recette.md)

**Exemple d’issue** : [#207](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207)

---

### 5.2 Procédure de recette
Réutiliser :
- [recette-socle.md](https://github.com/cloud-pi-native/documentation-interne-socle/blob/main/team-org/recette-socle.md)

---

### 5.3 Fichiers de configuration

#### Exemple de `.gitlab-ci-dso.yml` (pour REC-02)
```yaml
# À adapter selon le projet
include:
  - template: Maven/Build.gitlab-ci.yml

stages:
  - build
  - test
  - deploy

build:
  stage: build
  script:
    - mvn clean package
  artifacts:
    paths:
      - target/*.jar

# Step obligatoire pour contourner les restrictions de pull anonyme
docker-login:
  stage: build
  script:
    - echo "$CI_REGISTRY_PASSWORD" | docker login -u "$CI_REGISTRY_USER" --password-stdin $CI_REGISTRY
  rules:
    - if: $CI_COMMIT_BRANCH == "main"

deploy:
  stage: deploy
  script:
    - docker build -t $CI_REGISTRY_IMAGE:main .
    - docker push $CI_REGISTRY_IMAGE:main
```

#### Exemple de `values-demo.yml` (pour REC-02)
```yaml
# ingress doit être à la racine, pas sous image !
image:
  repository: registry.integ.dso.interieur.rie.gouv.fr/rec2026122301r02/java-demo
  tag: main
  digest: sha256:16c331963d4c1734e1cb7b5b480fa5ea6830011984e6cc744b25d51ea276810b

# Correct : ingress à la racine
ingress:
  enabled: true
  host: rec2026122301r02.app.integ.dso.minint.fr
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
```

---

## 6. Retours d’expérience (REX)

### 6.1 Erreurs fréquentes

| Réf. | Erreur | Solution | Issue associée |
|------|--------|----------|----------------|
| REM-02.1 | `values-demo.yml` dans le mauvais dépôt (`repo-applicatif` au lieu de `deploiement`) | Vérifier le dépôt cible avant commit | [#207](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207) |
| REM-02.2 | Noms avec tirets (`rec-02`) rejetés par la Console | Utiliser des noms sans tirets (`rec02`) | [#207](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207) |
| REM-02.3 | `ingress` sous `image` dans les values Helm | Placer `ingress` à la racine des values | [#207](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207) |

---

### 6.2 Bonnes pratiques

1. **Vérifier les chemins** :
   - Dans la Console, le fichier de values est **relatif au chemin du chart Helm**.
   - Exemple : Si le chart est dans `deploiement/helm`, les values doivent être dans `deploiement/helm/values-demo.yml` **ou** le chemin doit être ajusté dans la Console.

2. **Standardiser les identités** :
   - Créer un dépôt `socle-test-fixtures` avec :
     - Les alias des comptes de test.
     - Les droits attendus pour chaque rôle.
     - Les dépôts modèles à importer.

3. **Documenter les prérequis CI** :
   - Toujours inclure une step `docker login` dans les pipelines GitLab MI.
   - Vérifier que les images de base sont accessibles (ex: `registry-1.docker.io` peut être bloqué).

4. **Centraliser les charts Helm** :
   - Utiliser un dépôt Helm accessible (ex: GHCR) pour éviter les dépendances externes non autorisées.
   - Exemple : Publier `socle-recette-app` dans `ghcr.io/cloud-pi-native/charts`.

---

### 6.3 Feedback pour les équipes Socle/Service Team

| Feedback | Impact | Action suggérée |
|----------|--------|------------------|
| Step `docker login` nécessaire dans les pipelines | Bloquant pour les builds | Intégrer dans les templates CI ou documenter comme prérequis |
| Scan Trivy géré côté Harbor (pas dans GitLab CI) | Inattendu pour les opérateurs | Documenter dans la procédure de recette |
| Restrictions de pull anonyme sur `registry-1.docker.io` | Bloquant pour les builds | Clarifier les règles d’accès aux registries |

---

## 7. Intégration avec les autres skills

| Skill | Lien | Utilisation |
|-------|------|-------------|
| `cpn-dev` | [Lien](https://github.com/cloud-pi-native/skills/tree/main/cpn-dev) | Gestion des MR et des issues de recette |
| `cpn-test` | [Lien](https://github.com/cloud-pi-native/skills/tree/main/cpn-test) | Tests automatisés (Playwright) et gates CI |
| `cpn-doc` | [Lien](https://github.com/cloud-pi-native/skills/tree/main/cpn-doc) | Documentation des procédures et REX |
| `cpn-project` | [Lien](https://github.com/cloud-pi-native/skills/tree/main/cpn-project) | Gestion des projets GitHub et du board Socle |

---

## 8. Ressources utiles

### Références
- [Issue #156 : Enable a new operator to execute a Socle test campaign](https://github.com/cloud-pi-native/documentation-interne-socle/issues/156)
- [MR #206 : Procédure de recette et templates](https://github.com/cloud-pi-native/documentation-interne-socle/pull/206)
- [Campagne v10.0.0-rc.1 sur mi-integration (#207)](https://github.com/cloud-pi-native/documentation-interne-socle/issues/207)

### Dépôts
- [socle-recette-app](https://github.com/cloud-pi-native/socle-recette-app)
- [socle-recette-infra](https://github.com/cloud-pi-native/socle-recette-infra)
- [socle-recette-miroir-prive](https://github.com/cloud-pi-native/socle-recette-miroir-prive)
- [formation-cpin-*](https://github.com/orgs/cloud-pi-native/repositories?q=formation-cpin)

### Outils
- [Console DSO (MI)](https://console.integ.dso.interieur.rie.gouv.fr)
- [GitLab MI](https://gitlab.integ.dso.minint.fr)
- [Argo CD (MI)](https://gitops.integ.dso.minint.fr)
- [Harbor (MI)](https://registry.integ.dso.interieur.rie.gouv.fr)

---

## 9. Historique des versions

| Version | Date | Auteur | Changements |
|---------|------|--------|-------------|
| 0.1.0 | 2026-12-30 | Stéphane Trébel | Création initiale (basée sur #207) |
