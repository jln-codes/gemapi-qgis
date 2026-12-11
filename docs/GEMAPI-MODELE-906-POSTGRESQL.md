# GEMAPI-MODELE-906 — Sections AH, désignation et longueur

## Contrat métier commun

Le modèle SQLite 906 succède à 905 pour une évolution limitée aux sections AH. `ah_sections.designation` devient leur identification principale dans les tables, formulaires, listes, sélecteurs, synthèses, contextes et rapports. Il reste facultatif. La longueur et le commentaire ne font plus partie de cette identification.

Lorsque la désignation est vide ou ne contient que des espaces, le secours est `Section ` suivi des huit premiers caractères de l’UUID. Ce secours ne crée aucun champ métier supplémentaire. Une désignation renseignée est utilisée sans concaténation du parent, du commentaire ou de la longueur. Le contexte hiérarchique continue d’indiquer séparément l’AH parent.

La longueur géométrique est une information calculée en lecture seule, en mètres, depuis le tracé propre `geom_reference` et son SCR métrique de stockage. Elle reste distincte des dimensions déclarées et des mesures historiques des prestations. Aucune cardinalité, nomenclature, filiation, identité ou géométrie n’est modifiée.

## Adaptation SQLite/SpatiaLite

La seule colonne ajoutée est :

```sql
longueur_m REAL GENERATED ALWAYS AS (ST_Length(geom_reference)) VIRTUAL
```

Elle n’est pas arrondie. Une modification géométrique actualise immédiatement sa valeur ; une écriture explicite sur cette colonne est refusée. Le calcul plan utilise les coordonnées métriques de stockage, indépendamment du SCR d’affichage de QGIS. Les dix SCR admis restent EPSG:2154 et EPSG:3942 à 3950.

La seule vue modifiée est `v_objets_patrimoine`, dans sa branche `ah_sections` :

```sql
SELECT 'ah_sections', id,
       coalesce(nullif(trim(designation),''),'Section ' || substr(id,1,8))
FROM ah_sections
```

`PRAGMA user_version` passe à 906. Le catalogue installé, son empreinte, le dictionnaire et les diagrammes sont régénérés. Tous les autres objets du catalogue métier conservent leur définition ; aucune migration automatique de base personnelle n’est ajoutée.

## Présentation QGIS

Le fournisseur SpatiaLite de QGIS masque les colonnes générées dans ses champs. Comme pour les surfaces des stockages AH, le constructeur ajoute donc un miroir d’expression **de présentation**, `longueur_m_numerique = length($geometry)`, alias « Longueur géométrique (m) », double avec précision d’affichage 2, non modifiable, visible dans la table et la fiche. Ce miroir ne crée aucune colonne physique. La synthèse lit directement `longueur_m` dans SQLite.

Le champ d’expression `gemapi_section` est supprimé. Les expressions QGIS et `watercourse_labels.section_label_sql()` utilisent le même secours concis que la vue globale. La déclaration des mesures générées, le fournisseur QGIS et le miroir d’expression sont des adaptations techniques de cette édition ; ils n’imposent aucune parité physique avec PostgreSQL.

## Corrections exactes de Montagny

Les cinq désignations physiques étaient `NULL`. Les sources de référence sont `demo/data/14_patrimoine.json` et leur export reproductible `demo/sql/14_patrimoine.sql`.

| UUID de section | AH parent | Nouvelle désignation | Ancien commentaire | Nouveau commentaire |
|---|---|---|---|---|
| `bf9304f0-cc53-56e9-bad8-1dc06fc71db5` | RC du Pré des Saules | Section du Pré des Saules | Section de suivi fictive | `NULL` |
| `b0e238a8-89ae-541e-aa22-6d1449c6ae15` | ZEC de la Rosière | Section de la Rosière | Section de suivi fictive | `NULL` |
| `e61cca58-359c-5f85-9685-5221287cbfa8` | ZEC des Trois Saules | Section des Trois Saules | Section de suivi fictive | `NULL` |
| `9f4b02cf-58f1-5940-bdf7-01d9d54d39a3` | Prairie d’expansion de la Chalandraise | Section de la Chalandraise | Traversée complète du stockage | Identique |
| `be15a86e-82e1-5483-acfc-52e0c0b8fb87` | Stockage de fond de vallon des Vernières | Section des Vernières | Traversée complète du stockage | Identique |

La comparaison indépendante des 47 tables métier retrouve exactement ces huit différences d’attributs. Les cinq UUID, tracés, parents, révisions et historiques restent identiques. Les autres données de Montagny et les cinq JPEG sont conservés. [Résultats détaillés](GEMAPI-PARCOURS-02B.md).

## Handover PostgreSQL

À reprendre ultérieurement : la convention de désignation, la séparation identification/mesure et les huit corrections de données ci-dessus. Choisir le calcul PostgreSQL adapté à son architecture et à son SCR métrique ; ni le nom du miroir QGIS ni le choix SQLite d’une colonne virtuelle ne constituent une obligation PostgreSQL. Aucun code ni aucune donnée de gemapi-app n’est modifié dans ce chantier.

## Compatibilité des bases personnelles

L’extension 0.9.14 attend le modèle 906. Une base 905 est signalée incompatible et reste à utiliser avec sa distribution 0.9.13. Aucun changement de numéro manuel, migration silencieuse ou reconstruction d’une base personnelle n’est effectué. La reconstruction livrée concerne uniquement la démonstration fictive Montagny.
