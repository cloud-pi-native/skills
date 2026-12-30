---
name: cpn-security-advisory
description: >-
  Use when a security vulnerability is found or suspected in a cloud-pi-native
  repo: private advisory instead of a public issue, discreet fix PR,
  disclosure after deployment.
license: Apache-2.0
metadata:
  version: 1.0.0
---

# Signaler et corriger une vulnérabilité

Une vulnérabilité exploitable et non corrigée ne se décrit jamais en
public : ni issue, ni corps de PR, ni message de commit, ni discussion. La
politique de sécurité de l'organisation le demande, et un dépôt public
est lu par tout le monde, y compris par un attaquant. Le suivi se fait
dans un avis de sécurité privé (Security Advisory GitHub) ; la publication
vient après le déploiement du correctif.

## Frontière

Ce skill couvre la qualification, l'avis privé, la discrétion du correctif
et la publication. Il ne cherche pas les failles (`cpn-audit`), ne décrit
pas la mécanique de PR (`cpn-pr`) ni de commit (`cpn-commit`). Il prime sur
la règle « pas de PR sans issue » de `cpn-issue` : pour une vulnérabilité,
l'avis privé tient lieu d'issue.

## Qualifier

Avis privé quand les trois conditions sont réunies :

- la faille est dans le code, la configuration ou le déploiement d'un
  dépôt `cloud-pi-native` (pas seulement dans une dépendance) ;
- elle est exploitable : accès, données ou action hors des droits prévus ;
- elle n'est pas encore corrigée en production.

Sinon, le circuit normal s'applique (`cpn-issue`) : CVE déjà publique d'une
dépendance (alerte Dependabot), durcissement sans exploitation démontrée,
faille déjà corrigée partout. En cas de doute, traiter comme un avis privé :
on peut toujours publier plus tard, jamais dépublier.

## Prérequis

```bash
REPO=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
# politique en vigueur (dépôt, sinon organisation)
gh api repos/$REPO/contents/SECURITY.md --jq .content 2>/dev/null | base64 -d
gh api repos/cloud-pi-native/.github/contents/.github/SECURITY.md \
  --jq .content | base64 -d
gh api repos/$REPO/private-vulnerability-reporting   # {"enabled":true}
gh api graphql -f query="{repository(owner:\"${REPO%/*}\",name:\"${REPO#*/}\")
  {viewerPermission}}" --jq .data.repository.viewerPermission  # ADMIN/MAINTAIN
```

Sans droit de créer un avis, ne rien publier : rapporter `BLOCKED:` et
proposer le signalement privé (formulaire « Report a vulnerability » du
dépôt) ou le contact de `SECURITY.md`.

## Procédure

1. **Constater sans exploiter.** Une preuve minimale, sur un environnement
   hors production (preview, hors-prod) : un code de retour, pas une
   extraction de données. Ne sonder la production qu'avec l'accord explicite
   de l'utilisateur. Noter la date, l'environnement et la commande.
2. **Dédoublonner** contre les avis existants, brouillons compris, et les
   issues : `gh api repos/$REPO/security-advisories --jq '.[] |
   "\(.ghsa_id) \(.state) \(.summary)"'`.
3. **Créer l'avis en brouillon** (privé, visible des mainteneurs) avec le
   modèle ci-dessous. Champs requis par l'API : `summary`, `description`,
   `vulnerabilities[].package` (`ecosystem: "other"`, `name: "$REPO"` pour un
   produit non publié en paquet). Ajouter `severity`, `cwe_ids` et la plage
   `vulnerable_version_range` (dernière version publiée concernée).

   ```bash
   gh api --method POST repos/$REPO/security-advisories --input advisory.json \
     --jq '{ghsa_id, state, html_url}'
   ```

4. **Corriger discrètement.** Par défaut, une PR publique neutre :
   - titre et commit d'une ligne, au résultat attendu, sans « faille »,
     « vulnérabilité », route visée ni données exposées ;
   - corps d'une ligne, sans lien vers l'avis ni étapes de reproduction ;
   - le détail technique reste dans l'avis.

   Si le diff lui-même rend l'exploitation évidente et le risque élevé,
   proposer plutôt le fork privé temporaire de l'avis
   (`POST repos/$REPO/security-advisories/<GHSA>/forks`). Selon la doc
   GitHub, les status checks n'y tournent pas, les protections de branche
   ne s'appliquent pas au merge et seul un admin ou un security manager
   peut merger : tests et revue se font hors CI. Le choix revient à
   l'utilisateur.
5. **Rattraper une fuite.** Si un texte public décrit déjà la faille (corps
   de PR, commit, commentaire), le réduire à une ligne. Réécrire un commit
   poussé demande un push forcé : demander l'accord, utiliser
   `--force-with-lease`. Prévenir que l'historique des modifications d'un
   corps de PR reste lisible (menu « edited », suppression par un admin
   seulement) et qu'un commit écrasé reste accessible par son SHA.
6. **Publier après déploiement.** Une fois le correctif livré dans une
   version et déployé sur toutes les instances, et la preuve négative
   refaite : renseigner `patched_versions`,
   puis publier avec l'accord de l'utilisateur
   (`PATCH .../security-advisories/<GHSA>` avec `"state": "published"`).
   Demander un CVE seulement si l'utilisateur le veut
   (`POST .../<GHSA>/cve`).

## Modèle d'avis

En français, pour les mainteneurs. Sections : **Résumé** (ce qui est
exposé, à qui, sans authentification ou avec quels droits), **Cause**
(fichier et fonction, depuis quand, versions concernées), **Constat** (date,
environnement hors production, commande, résultat ; préciser ce qui n'a pas
été testé), **Exposition** (données ou actions, et ce qui n'est pas
possible), **Correctif** (PR, effet sur les utilisateurs légitimes), **À
faire** :

```markdown
- [ ] Merger <PR> et le livrer dans une version.
- [ ] Déployer sur toutes les instances.
- [ ] Refaire la preuve négative après déploiement.
- [ ] Renseigner la version corrigée, puis publier cet avis.
```

## Pitfalls

- `cpn-issue` et `cpn-audit` ouvrent une issue par constat : pour une
  vulnérabilité exploitable, c'est la publier. Vérifier `SECURITY.md` avant
  tout `gh issue create` qui parle de sécurité.
- Un titre « neutre » qui nomme la route et l'absence de contrôle reste une
  divulgation. Formuler le résultat attendu, pas le défaut.
- Réduire un corps de PR n'efface pas l'ancienne version : l'historique
  « edited » est public sur un dépôt public.
- Un brouillon d'avis n'alerte personne : citer son lien à l'utilisateur et
  aux mainteneurs concernés par un canal privé.
- Ne pas citer le GHSA dans la PR publique avant publication : le lien
  attire l'attention, même si la page reste privée.

## Verify

```bash
gh api repos/$REPO/security-advisories/<GHSA> \
  --jq '{state, severity, cwe_ids, vulnerabilities}'   # state: draft
gh pr view <PR> --repo "$REPO" --json title,body       # une ligne, neutre
git log -1 --format=%B <commit>                        # une ligne, neutre
```

Rapporter : la qualification et ses raisons, le lien de l'avis (brouillon),
la PR et sa neutralité vérifiée, ce qui a fuité et ce qui reste visible, les
cases restantes jusqu'à la publication.

## See also

- `references/cloud-pi-native.md` — org scope, conventions and security
  policy assumed throughout this skill; read first.
- `cpn-audit` — finds vulnerabilities; route exploitable ones here.
- `cpn-issue` — the normal circuit for everything this skill does not
  qualify.
- `cpn-pr`, `cpn-commit` — PR and commit mechanics for the fix.
