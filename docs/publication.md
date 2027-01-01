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
modele=926
lot="audits/recette-$revision"
gh run view "$execution" --repo "$depot" --json headSha,status,conclusion,event,headBranch
gh run download "$execution" --repo "$depot" --name gemapi-recette --dir "$lot"
for edition in gemapi seah-suivi; do
    (cd "$lot/$edition" && grep -Fx "# Source $revision" "manifeste-$modele.sha256" && sha256sum -c "manifeste-$modele.sha256")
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
- Vérifier les liens du README et les empreintes des fichiers téléchargés dans un dossier distinct en rejouant le vérificateur de distribution avec le SHA publié. Consigner le résultat de la publication après vérification.

## Publication consolidée 0.9.68

| Édition | Tag publié | Actif installable |
| --- | --- | --- |
| GEMAPI-QGIS | `gemapi-925-0.9.68` | `gemapi-qgis-0.9.68.zip` |
| SEAH-Suivi | `seah-suivi-925-0.9.68` | `seah-suivi-qgis-0.9.68.zip` |

Chaque release comprend aussi `manifeste-925.sha256`, `LISEZ-MOI.md`, `LICENSE`, `NOTICE`, `SOURCES.md` et `QUALIFICATION.md` de son édition. Les deux ZIP de missions de qualification ne font pas partie des actifs.

Les notes de version précisent l’édition, les usages, les versions compatibles effectivement testées, le modèle SQLite 925, le format terrain 16, le SHA complet, l’exécution CI, les conditions de recette, les réserves applicables et le lien vers la [procédure d’installation](../README.md#essayer-en-quelques-minutes). La [réserve SQLite 3.53.4](GEMAPI-SQLITE-INTEGRITE-01.md) reste applicable.

Les deux éditions ont été publiées le 28 décembre 2026 à partir des actifs exacts de la [CI 52180080332](https://github.com/jln-codes/gemapi-qgis/actions/runs/52180080332). Le SHA des deux tags est `e37379b4bd2344921fa4cfeb33d3111825f35e9b`. Les vérifications après publication portent sur les quatorze actifs téléchargés depuis GitHub et leurs manifestes. Les mises à jour documentaires ultérieures conservent les tags et les actifs à cette révision.

| Release | SHA-256 du ZIP installable |
| --- | --- |
| [GEMAPI-QGIS 0.9.68](https://github.com/jln-codes/gemapi-qgis/releases/tag/gemapi-925-0.9.68) | `35e5ab66eb456a9857747d8144376aa5a4661d5eb21ce4907747d8c77f7ebeb3` |
| [SEAH-Suivi 0.9.68](https://github.com/jln-codes/gemapi-qgis/releases/tag/seah-suivi-925-0.9.68) | `8e0cfebd08725a29db888ef68ebffd77ac08c7057985b57ff3f9f6d2911564b9` |

## Publication consolidée 0.9.71

Les deux éditions ont été publiées le 31 décembre 2026 à partir des actifs exacts de la CI consolidée. La recette humaine est clôturée avec cinq vérifications validées. Les tags pointent sur la révision applicative `b6278a5a385d147d39fc0730f123365f9d31c130`. Les branches `main` et `development` intègrent aussi la clôture documentaire de la recette et le bilan de publication. [CI 52840197040](https://github.com/jln-codes/gemapi-qgis/actions/runs/52840197040)

| Édition et tag | SHA-256 du ZIP installable |
| --- | --- |
| GEMAPI-QGIS · [`gemapi-925-0.9.71`](https://github.com/jln-codes/gemapi-qgis/releases/tag/gemapi-925-0.9.71) | `689204bebe53af584fbbb88caf6598e337f2e7906046eb39fea5ea0428ec6405` |
| SEAH-Suivi · [`seah-suivi-925-0.9.71`](https://github.com/jln-codes/gemapi-qgis/releases/tag/seah-suivi-925-0.9.71) | `67b70c0f415107d6a0ff60fe37385e372878cae714963dcb14b0217dbfb8f891` |

Les quatorze actifs téléchargés depuis les releases publiques ont été comparés octet pour octet aux actifs qualifiés. Les manifestes et les ZIP ont été vérifiés. Les rapports de qualification joints conservent l’état de la qualification technique au moment de la CI. Le modèle SQLite 925 et le format terrain 16 restent applicables, ainsi que la [réserve SQLite 3.53.4](GEMAPI-SQLITE-INTEGRITE-01.md).

## Publication 0.9.72

Les deux éditions ont été publiées le 2 janvier 2027 sur la révision qualifiée `71b817ca58a82e54822fb0bb0488c6083e7ee0bc`. SQLite 926 et le format terrain 16 constituent le socle de cette version. Les sept actifs par édition sont issus de `gemapi-recette` (`18427615083`). Les quatorze téléchargements publics sont identiques aux fichiers qualifiés. [CI 53201061632](https://github.com/jln-codes/gemapi-qgis/actions/runs/53201061632)

| Édition et tag | SHA-256 du ZIP installable |
| --- | --- |
| GEMAPI-QGIS · [`gemapi-926-0.9.72`](https://github.com/jln-codes/gemapi-qgis/releases/tag/gemapi-926-0.9.72) | `2589ef544011260015cecc7601fbfcfbfb54857771b46fcdcd34f9b0ca21288c` |
| SEAH-Suivi · [`seah-suivi-926-0.9.72`](https://github.com/jln-codes/gemapi-qgis/releases/tag/seah-suivi-926-0.9.72) | `8d07e1520b5b3685cf6ed55645be8c8b31fd09d89c35c5163954ed4fdcb61ab5` |

La recette humaine a validé l’unicité des désignations patrimoniales, la validation et l’invalidation descendantes, la création d’un désordre « Dégradation de palplanches » dans la catégorie 7 et la collecte photographique avec QField sur Android suivie du retour de mission. La mise à niveau 925 → 926 est qualifiée sur Montagny et s’effectue explicitement après sauvegarde. [Procédure de mise à niveau](../model/README.md#reprise-explicite-de-sqlite-925-vers-926)

La réserve de téléchargement d’Open Sans pendant la réinstallation est non bloquante. Les rapports joints décrivent la qualification technique au moment de la CI. La recette humaine figure dans les notes des releases. [Réserve d’intégrité SQLite 3.53.4](GEMAPI-SQLITE-INTEGRITE-01.md)
