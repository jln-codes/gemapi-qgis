# Publier une version qualifiée

La [CI de qualification](../.github/workflows/qualification.yml) construit les quatre ZIP de chaque édition une seule fois depuis la révision testée. Elle garde le lot `gemapi-recette` pendant 30 jours et les preuves de qualification pendant 14 jours. GitHub Releases héberge les fichiers destinés aux utilisateurs. La mise en ligne relève du responsable de livraison après recette humaine et SEAH-01C.

## Préparer le candidat

1. Vérifier dans le dépôt de destination la réussite de la CI, son SHA complet et son déclenchement sur la branche de livraison. Sélectionner l’exécution qui porte le SHA exact du futur tag. Une exécution de pull request peut tester un commit de fusion temporaire.
2. Télécharger le lot de cette exécution depuis GitHub et travailler depuis les sources au SHA retenu, dans un environnement Linux conforme à la [procédure de construction](construction.md).
3. Vérifier le manifeste, les quatre ZIP de chaque édition et leur contenu. Conserver ce lot exact pendant la recette humaine.

```sh
depot=proprietaire/depot
execution=123456789
revision=$(git rev-parse HEAD)
lot="audits/recette-$revision"
gh run view "$execution" --repo "$depot" --json headSha,status,conclusion,event,headBranch
gh run download "$execution" --repo "$depot" --name gemapi-recette --dir "$lot"
export QT_QPA_PLATFORM=offscreen QGIS_PREFIX_PATH=/usr PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=.:plugin
for edition in gemapi seah-suivi; do
    (cd "$lot/$edition" && grep -Fx "# Source $revision" manifeste-919.sha256 && sha256sum -c manifeste-919.sha256)
done
```

Conserver les lots courants et leurs rapports dans `dist/gemapi/` et `dist/seah-suivi/`. Les preuves détaillées restent sous `audits/`. Comparer `headSha` à `revision` avant tout dépôt d’actifs. Le contrôle vérifie la liste fermée de fichiers et leurs empreintes. En cas d’expiration de l’artefact, relancer la qualification pour ce SHA et identifier le nouveau lot par son manifeste. Les identités des missions et certains instants métier peuvent varier d’une construction à l’autre. [Documentation de téléchargement des artefacts](https://cli.github.com/manual/gh_run_download).

## Préparer la page de téléchargement

- Après autorisation, créer un tag nommé pour l’édition et la livraison, en y associant le SHA qualifié. Utiliser un tag distinct pour chaque candidat publié. Vérifier côté GitHub que le tag pointe bien sur ce SHA. Par exemple, `gemapi-919-0.9.46-qfield-0.9.12-rc.1` identifie une première préversion.
- Créer manuellement un brouillon GitHub Release sur ce tag. Joindre chaque ZIP comme actif individuel, puis joindre le manifeste et les quatre fichiers d’accompagnement et le rapport. Les notes donnent l’édition, les versions Desktop et QField, le modèle, le format terrain, le SHA, l’exécution CI et le statut de la recette.
- Utiliser le statut de préversion tant que la recette requise reste ouverte. Après sa validation, conserver les octets qualifiés pour la publication stable. Tout changement aux actifs requiert une nouvelle qualification du lot avec une identification distincte.
- Contrôler chaque téléchargement depuis la page de la Release dans les conditions d’accès des destinataires. Le chemin durable d’un actif est `/releases/download/<tag>/<nom-du-fichier>`. [Documentation GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases).

Actifs du lot GEMAPI 919 actuel

- `gemapi-qgis-0.9.46.zip`
- `gemapi-qfield-0.9.12.zip`
- `montagny-terrain-919.zip`
- `montagny-terrain-919-selectif.zip`
- `manifeste-919.sha256`, `LISEZ-MOI.md`, `LICENSE`, `NOTICE`, `SOURCES.md`

Après mise en page de la Release, contrôler ses actifs, puis vérifier les empreintes des fichiers téléchargés dans un dossier distinct en rejouant le vérificateur de distribution avec le SHA publié.

Pour SEAH-Suivi, les extensions sont `seah-suivi-qgis-0.9.46.zip` et `seah-suivi-qfield-0.9.12.zip`. Les noms des missions sont identiques dans les deux lots. Garder les dossiers, les tags et les actifs séparés.
