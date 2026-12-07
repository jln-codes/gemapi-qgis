# Relations du projet QGIS de Montagny

> Document historique du modèle 900. Le contrat courant 901 et les différences de catalogue sont décrits dans [GEMAPI-SIMPLIFICATION-01](GEMAPI-SIMPLIFICATION-01.md).

Le projet `dist/prestations_demo.qgz` contient 71 relations sur les UUID du modèle GEMAPI. Le FID numérique est propre au fournisseur SpatiaLite. Il correspond au ROWID des tables ou au champ `qgis_fid` des vues de consultation.

## Vérifier une relation

Dans **Projet → Propriétés → Relations**, relever la couche source, le champ de rattachement, la couche cible et son champ d’identité. Pour une table source, la commande suivante donne les colonnes déclarées dans la base.

```sql
PRAGMA foreign_key_list(prestations);
```

Une relation de navigation peut partir d’une vue. Les vues `qgis_*` reprennent les UUID des tables ou projections métier. Une même clé étrangère sert ainsi dans le catalogue et dans plusieurs couches cartographiques. Les vues `prestations__ah` et `prestations__sites_terrestres` permettent aussi de naviguer vers un parent de regroupement.

Les widgets **RelationReference** et les éléments **Relation d’éditeur d’attributs** utilisent l’identifiant QGIS stable de la relation. Les références aux couches figurent aussi dans leurs options, avec l’identifiant de la couche, le fournisseur et la source locale. Les noms visibles peuvent évoluer indépendamment des identifiants.

## Éditer et vérifier le projet

Le projet utilise les groupes de transactions SpatiaLite. Dans les tables modifiables, utiliser l’édition native avec le plugin GEMAPI-App actif. Le contexte d’auteur est ouvert sur la transaction de QGIS. Les vues de consultation conservent leurs actions de formulaire. Le traitement d’un repère de digue ou d’une section AH vérifie la révision et la signature de son support.

Pour déplacer la démonstration, copier le QGZ, le fichier SQLite et `photos/` ensemble. [Reconstruction et recette de Montagny](../demo/README.md)
