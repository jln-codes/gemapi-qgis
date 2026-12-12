# Conversion d’une base GEMAPI 908 vers 909

Exécuter la commande depuis le dépôt avec Python et l’extension chargeable SpatiaLite. Choisir un dossier de destination neuf à côté du projet source.

```sh
python3 -m model.convertir_909 ancien/montagny.sqlite nouveau
```

Ajouter `--racine-medias ancien/projet` si la photothèque et le QGZ sont dans un autre dossier que la base. La commande ouvre la source en lecture seule et vérifie l’application, la version, l’intégrité SQLite et les recherches de clés étrangères. Elle reconstruit le catalogue pour le SCR de la source, recopie les données et contrôle les lignes insérées. Le dossier neuf contient la base 909, les fichiers de la photothèque autorisée et `conversion-identites-909.json`. Le QGZ 909 peut ensuite être créé avec **Ouvrir une base** dans gemapi-qgis 0.9.19.

Le relevé contient les valeurs historiques de `modifie_par`, la décision de résolution pour chaque valeur non NULL, et les valeurs non NULL des trois champs retirés. Conserver ce fichier dans le dossier de travail privé. La démo publique et ses archives ne l’embarquent pas.

| Source historique | Traitement |
| --- | --- |
| UUID exact d’un technicien | Repris dans `modifie_par`, y compris si le technicien est aujourd’hui désactivé |
| Ancien login ou nom complet avec prénom | Repris si la valeur désigne un seul technicien, après normalisation de la casse et des espaces |
| Valeur ambiguë, inconnue, vide ou technique comme `postgres` | FK laissée à NULL et valeur non NULL conservée dans le relevé |
| Observateur, photographe | Valeur source conservée dans le relevé |
| Ancien auteur de création absent | `cree_par` à NULL, y compris pour les lignes dont le dernier auteur a pu être résolu |
| Date de création absente dans les types et statuts historiques | NULL, avec une date attribuée lors des nouvelles créations |

Les dates de modification historiques restent intactes indépendamment de la résolution d’identité. Les chemins photographiques restent identiques. La conversion copie les fichiers du dossier `photos/` lorsqu’ils se résolvent à l’intérieur de ce dossier. Le relevé signale les chemins absolus historiques, les références non portables et les fichiers manquants ou extérieurs. Un chemin absolu conservé dépend toujours de son emplacement source.

## Conservation sur Montagny

| Contrôle 908 | Résultat dans la copie 909 |
| --- | --- |
| 722 derniers auteurs `postgres`, 13 derniers auteurs NULL | 735 FK NULL, 722 valeurs sources inventoriées |
| 161 observations, 110 fiches photo, quatre techniciens | Colonnes retirées entièrement NULL sur la source Montagny |
| 100 prestations et 100 désordres | Effectifs, UUID, relations, géométries, mesures et horodatages conservés |
| 90 JPEG présents et 20 références volontairement absentes | 90 fichiers vérifiés octet par octet et 20 absences indiquées dans le relevé |
| Cas synthétiques injectés dans une deuxième copie 908 | UUID exact et login unique récupérés, attribution ambiguë et compte inconnu laissés à NULL |
| Vérifications | Intégrité SQLite correcte, aucune violation de clé étrangère, empreinte source inchangée |

Le test compare les colonnes métier communes de chaque table physique. Les différences autorisées portent sur les auteurs résolus, les trois colonnes retirées et les nouveaux champs de traçabilité. La recette utilise exclusivement les données fictives de Montagny.

```sh
python3 -m tests.model.qualifier_identite_909 ancien/montagny.sqlite audits/qualification-909
```
