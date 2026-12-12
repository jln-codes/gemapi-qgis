# Handover PostgreSQL du modèle GEMAPI 909

## Règles métier communes

- Les prestataires représentent les structures qui réalisent les interventions. Les techniciens restent dans un référentiel indépendant. La prestation conserve `prestataire_id` et `technicien_id`.
- Le technicien responsable du suivi et l’auteur de la saisie sont des informations distinctes. Les champs `observations.observateur` et `photos.photographe` sont retirés des fiches et rapports.
- La traçabilité métier comporte `cree_le`, `cree_par`, `date_modification` et `modifie_par`. Une modification ordinaire conserve le créateur et la date de création. La provenance inconnue reste à NULL. Les valeurs d’origine sont conservées dans un relevé de conversion privé.
- Le retour d’un projet terrain distingue l’auteur de la collecte et l’auteur de l’intégration. La date de capture et l’instant d’écriture de la révision canonique restent distincts.

## Décisions physiques SQLite

SQLite utilise des FK nullable vers `techniciens.id` avec `ON DELETE RESTRICT` pour `cree_par` et `modifie_par`. Le technicien actif est choisi dans QGIS. Une transaction d’écriture ordinaire utilise un seul auteur et les déclencheurs attribuent les métadonnées. Le premier technicien d’une base neuve est enregistré par un amorçage sans auteur. La désactivation conserve la résolution des anciens noms.

PostgreSQL peut s’appuyer sur les comptes authentifiés pour sa traçabilité. L’équipe gemapi-app devra examiner la correspondance éventuelle avec les techniciens, les droits d’import d’identités et la conservation des valeurs historiques. `techniciens.login` est retiré côté SQLite. Son maintien ou son remplacement dans PostgreSQL dépend de son rôle dans l’authentification ou la résolution des comptes.

La conversion 908 → 909 résout seulement les UUID exacts et les noms complets ou anciens logins attribuables à un seul technicien. Les valeurs `postgres`, ambiguës ou inconnues sont relevées sans attribution. L’ancien observateur ou photographe ne détermine pas l’auteur informatique. Les UUID métier et la photothèque sont conservés. [Rapport et procédure de conversion](GEMAPI-IDENTITE-01-CONVERSION.md)
