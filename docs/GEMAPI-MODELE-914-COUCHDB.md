# Transmission migration CouchDB — Emprises 914

> Transmission historique. Les commandes de conversion de l’époque se rejouent avec leurs [sources d’origine](historique.md). Pour une reprise neuve, utiliser le [contrat 917](GEMAPI-REFERENTIELS-01-MIGRATION.md).

## Périmètre

Les 232 emprises associatives projetées restent à qualifier. Aucune n’est reclassée dans ce chantier. Ne pas appliquer aux projections CouchDB la règle de reprise des liens d’une base GEMAPI 913 déjà constituée. Le convertisseur `model.convertir_914` est réservé à ces bases 913.

## Préparer chaque prestation

1. Conserver l’identité de la prestation et la correspondance avec la référence source dans un relevé de migration privé. Vérifier le patrimoine principal unique. Préserver la quantité déclarée et l’unité indépendamment du nombre d’objets et de parties géométriques.
2. Inventorier séparément les relations prouvées avec des composants et avec des désordres. Dédupliquer les couples, conserver les UUID justifiés, distinguer les références non résolues. Un composant nouvellement lié doit être un enfant direct du principal autorisé. Signaler les écarts de filiation historique.
3. Déterminer la provenance du cliché à partir des informations métier disponibles. Pour chaque lien qualifié, renseigner explicitement `contribue_emprise` dans le pivot concerné. Le rôle 0 exprime un lien simple et le rôle 1 une source géométrique. Une incertitude doit rester à arbitrer dans le relevé privé. Ni proximité, ni égalité de forme, ni date technique, ni simple présence d’une association ne justifient un classement.
4. Si les sources sont qualifiées, choisir exclusivement des composants ou exclusivement des désordres comme contributeurs. Les deux catégories restent associables. À défaut de source contributrice, justifier une localisation propre ou la capture du principal. Ne pas inventer d’emprise, d’auteur ou de date.
5. Conserver un cliché historique documenté, son SCR et son instant. Une différence avec les objets actuels appelle un diagnostic. Ne pas remplacer cette forme à l’import par l’agrégat courant. Réserver la restauration historique à une procédure dédiée qualifiée sur données fictives. Pour toute **nouvelle** capture associative, employer le BLOB et l’origine de `v_emprises_associations` après application des rôles dans la transaction protégée.

## Contrôle de lot

Comparer source, correspondances et cible par UUID, mesurer séparément les points, longueurs et surfaces, contrôler l’origine, les rôles et les deux ensembles de liens. Consigner les collisions, doublons, écarts de géométrie, incertitudes et références photo non résolues hors du dépôt. Vérifier sur une seconde connexion le contexte vide, les clés étrangères et l’intégrité après validation. Conserver les cas ambigus à part jusqu’à arbitrage. Respecter la [réserve SQLite 3.53.4](GEMAPI-SQLITE-INTEGRITE-01.md).
