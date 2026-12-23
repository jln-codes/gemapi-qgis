# Publier une version qualifiée

La [CI de qualification](../.github/workflows/qualification.yml) construit les deux ZIP installables depuis la révision testée. Elle conserve le lot `gemapi-recette` pendant 30 jours et les preuves de qualification pendant 14 jours. GitHub Releases héberge les fichiers destinés aux utilisateurs. La publication exige la qualification technique de la révision exacte, la validation de la recette humaine et une autorisation explicite de l’utilisateur.

## Étape A — Préparer le candidat

1. Finaliser les documents et captures de Montagny, contrôler le contenu public et pousser la révision sur `development`.
2. Vérifier la réussite de la CI et le SHA complet du commit. Sélectionner l’exécution qui porte le SHA exact du futur tag. Une exécution de pull request peut tester un commit de fusion temporaire.
3. Télécharger le lot de cette exécution depuis GitHub et travailler depuis les sources au SHA retenu, dans un environnement Linux conforme à la [procédure de construction](construction.md).
4. Vérifier le manifeste, le ZIP installable de chaque édition et leur contenu. Conserver ce lot exact pendant la recette humaine. Les missions Montagny complète et sélective restent dans `audits/` pour la qualification.

```sh
depot=jln-codes/gemapi-qgis
execution=123456789
revision=$(git rev-parse HEAD)
lot="audits/recette-$revision"
gh run view "$execution" --repo "$depot" --json headSha,status,conclusion,event,headBranch
gh run download "$execution" --repo "$depot" --name gemapi-recette --dir "$lot"
for edition in gemapi seah-suivi; do
    (cd "$lot/$edition" && grep -Fx "# Source $revision" manifeste-924.sha256 && sha256sum -c manifeste-924.sha256)
done
python3 scripts/check_public_content.py "$lot"
```

Conserver les lots courants et leurs rapports dans `dist/gemapi/` et `dist/seah-suivi/`. Les preuves détaillées restent sous `audits/`. Comparer `headSha` à `revision` avant tout dépôt d’actifs. En cas d’expiration de l’artefact, relancer la qualification pour ce SHA et identifier le nouveau lot par son manifeste. [Documentation de téléchargement des artefacts](https://cli.github.com/manual/gh_run_download).

L’étape A se termine avec les lots vérifiés et les réserves de recette présentées à l’utilisateur. `main`, les tags distants et les releases restent dans leur état initial.

## Étape B — Publier après autorisation

- Vérifier la confirmation explicite de la recette humaine et l’autorisation de publication. Aligner `main` sur la révision qualifiée par avance rapide. Si les branches divergent, soumettre le point à arbitrage. Vérifier que le SHA exact qualifié est en tête de `main`.
- Créer un tag distinct pour chaque édition, conformément au tableau ci-dessous. Vérifier sur GitHub que chacun pointe vers le même SHA qualifié.
- Créer une GitHub Release sur chaque tag. Joindre les sept fichiers du dossier de distribution prévu. Tout changement aux actifs requiert une nouvelle qualification du lot avec une identification distincte. Utiliser les octets qualifiés issus de la CI, y compris les rapports de qualification et manifestes.
- Publier les deux releases après vérification des brouillons. Contrôler chaque téléchargement depuis la page de la Release dans les conditions d’accès des destinataires. Le chemin durable d’un actif est `/releases/download/<tag>/<nom-du-fichier>`. [Documentation GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases).
- Vérifier les liens du README et les empreintes des fichiers téléchargés dans un dossier distinct en rejouant le vérificateur de distribution avec le SHA publié. Clôturer GEMAPI-PUBLICATION-01 après vérification.

## Release corrective 0.9.66

| Édition | Tag prévu | Actif installable |
| --- | --- | --- |
| GEMAPI-QGIS | `gemapi-924-0.9.66` | `gemapi-qgis-0.9.66.zip` |
| SEAH-Suivi | `seah-suivi-924-0.9.66` | `seah-suivi-qgis-0.9.66.zip` |

Chaque release comprend aussi `manifeste-924.sha256`, `LISEZ-MOI.md`, `LICENSE`, `NOTICE`, `SOURCES.md` et `QUALIFICATION.md` de son édition. Les deux ZIP de missions de qualification ne font pas partie des actifs.

Les notes de version précisent l’édition, les usages, les versions compatibles effectivement testées, le modèle SQLite 924, le format terrain 16, le SHA complet, l’exécution CI, les conditions de recette, les réserves applicables et le lien vers la [procédure d’installation](../README.md#essayer-en-quelques-minutes). La [réserve SQLite 3.53.4](GEMAPI-SQLITE-INTEGRITE-01.md) reste applicable.
