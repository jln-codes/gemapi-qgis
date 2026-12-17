# Handover CouchDB — Prestations et captures du modèle 912

> Transmission historique. Les commandes de conversion de l’époque se rejouent avec leurs [sources d’origine](historique.md). Pour une reprise neuve, utiliser le [contrat 917](GEMAPI-REFERENTIELS-01-MIGRATION.md).

> Handover historique 912. Pour la reprise courante, lire le [handover 913](GEMAPI-PATRIMOINE-MULTIPLE-02-COUCHDB.md).

La reprise cible d’abord les tables physiques du modèle 912. Importer les référentiels, les auteurs existants, les patrimoines structurants et leurs composants ainsi que les désordres avant les prestations et leurs liens. Garder hors du dépôt le rapprochement des identifiants sources, les données institutionnelles et les relevés d’incompatibilité.

Pour chaque fiche source, relever l’identité stable, l’objet principal attesté, les objets secondaires attestés, le dessin éventuel, son CRS, sa date et la provenance des mesures. Attribuer une seule FK principale. Valider chaque composant dans la matrice réelle de filiation et vérifier son appartenance directe au principal. Les listes mixtes, les composants transférés depuis un autre parent, les liens ambigus et les liens susceptibles d’être tantôt des désordres, tantôt des composants nécessitent un arbitrage sur la source. Ne pas déduire une association d’un nom, de coordonnées proches ou d’un recouvrement. Préserver les identifiants stables de la source dans la table de rapprochement de la migration.

| Cas source qualifié | Écriture dans 912 |
| --- | --- |
| Liens vers désordres | Préserver ou créer les liens dans `desordres_prestations`. Capturer l’emprise agrégée, même pour une prestation dont le principal est un composant. |
| Liens vers composants | Choisir le patrimoine principal attesté et écrire `prestations_objets` avec une seule FK de composant par lien. Les objets appartiennent à une même famille et à une même dimension. |
| Sans lien avec dessin propre | Importer la forme attestée, avec origine `Prestation`. |
| Sans lien avec géométrie du parent attestée | Capturer le parent avec origine `Patrimoine de rattachement`. |
| Aucune emprise valide, dimensions mélangées ou preuve incomplète | Verser la fiche, les liens et la géométrie source au relevé privé à instruire. |

Transformer les formes du SCR source vers le SCR de stockage avant insertion. Ne pas inventer d’emprise pour rendre la fiche importable. Une forme capturée au moment de la migration porte la date effective de cette opération. Elle ne prouve pas l’emprise à la date d’intervention historique. En cas d’écart, conserver le dessin source, le SCR, les mesures historiques, la quantité déclarée et la justification du choix. Pour les données 911, utiliser le diagnostic et la conversion explicite du dépôt.

Écrire dans une transaction par lot cohérent avec un contexte GEMAPI. Garder distincts l’UUID du lien, celui du composant et celui de la prestation. Récupérer l’emprise liée depuis `v_emprises_associations` dans la même transaction, fermer `_ecriture`, puis valider. Les auteurs techniques inconnus des anciennes données restent des cas de reprise documentés. Les écritures ordinaires utilisent un technicien actif. Comparer les UUID, FK, géométries, mesures, effectifs et médias depuis une connexion indépendante. Rejouer sur une copie fictive avant toute migration réelle.

[Contrat, SQL et compatibilité](historique.md)
