# Modèle 907 · Transmission métier pour PostgreSQL

Ce document décrit l’ancienne règle 907. La règle d’unicité transmise pour 908 remplace explicitement la possibilité de partager un chemin. [Modèle 908](GEMAPI-MODELE-908-POSTGRESQL.md).

## Règles communes

Une fiche photographique appartient à une prestation ou à une observation. Chaque parent accepte zéro à plusieurs fiches. Le contrôle porte sur l’exclusivité des deux clés et sur l’existence du parent. Les désordres accèdent aux photographies à travers leurs observations. Une suppression de parent en présence de fiches photo est refusée. Une suppression de référence n’efface aucun fichier.

Chaque fiche conserve son UUID, sa désignation, son commentaire, sa date de prise de vue éventuelle, son photographe, sa validation, sa révision et sa traçabilité. Plusieurs UUID peuvent pointer vers le même fichier. L’ordre positif s’applique par parent. La lecture tranche les égalités par UUID des fiches. Le rapport détaillé des prestations retient les deux premières fiches, dans cet ordre, avec leurs commentaires et un état explicite pour les images indisponibles.

## Implémentation SQLite et reprise

SQLite ajoute `photos.prestation_id` et rend `photos.observation_id` nullable. Les deux FK utilisent `ON DELETE RESTRICT` avec un CHECK d’exclusivité. Deux index couvrent parent, ordre et UUID. Un index de recherche remplace l’unicité de `storage_key`. Les quatre champs historiques disparaissent de `prestations` et de ses vues. `v_references_photographiques` expose les fiches ayant un chemin renseigné. La filiation expose aussi Prestation → Photographie. Le PDF garde son interface interne à deux emplacements, alimentée par une sous-requête indexée.

La reprise associe l’ancien numéro d’emplacement à `ordre`. Le UUID v5 dérive de `gemapi-qgis:photo-906:<uuid-prestation>:<emplacement>` dans l’espace de noms URL. Les anciens chemins et commentaires sont conservés. Une fiche contenant seulement un commentaire a un chemin vide ou NULL. Les métadonnées de prise de vue demeurent inconnues et la fiche reprend la traçabilité du parent. Les photographies d’observation conservent leurs UUID et métadonnées. Leur ordre initial suit la date décroissante puis l’UUID croissant.

Les fichiers Desktop sont stockés sous `photos/<uuid>.<extension>`, relativement au projet. La publication sans écrasement, le journal et la récupération appartiennent à l’implémentation locale. Un déploiement PostgreSQL peut utiliser un stockage physique différent et doit conserver l’indépendance entre identités de fiche et de fichier.
