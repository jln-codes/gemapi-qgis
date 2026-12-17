# Handover CouchDB — Reprise MIG-SQLITE-07B-R vers 913

> Transmission historique. Les commandes de conversion de l’époque se rejouent avec leurs [sources d’origine](historique.md). Pour une reprise neuve, utiliser le [contrat 917](GEMAPI-REFERENTIELS-01-MIGRATION.md).

Ce document remplace les restrictions dimensionnelles et familiales du [handover 912](GEMAPI-PATRIMOINE-MULTIPLE-01-COUCHDB.md). La migration des données professionnelles reste hors de ce chantier ; les corpus, rapprochements et diagnostics demeurent privés.

Importer les référentiels, auteurs, patrimoines et désordres avant les prestations. Retenir un principal unique attesté. Plusieurs familles secondaires sont admises parmi les sept FK existantes, sous le même parent direct que le principal. Une opération exclusivement consacrée à un composant doit de préférence le prendre comme principal ; le SQL n’exige toutefois pas deux composants secondaires. Ne pas créer de relation secondaire redondante vers le principal.

| Source attestée | Traitement 913 |
| --- | --- |
| Composants de familles ou dimensions différentes, parent direct commun | Créer `prestations_objets`, puis capturer la vue canonique dans la transaction. |
| Désordres de dimensions différentes | Créer `desordres_prestations`, y compris si le principal est un composant, puis capturer. |
| Composants et désordres simultanés | Refus ; arbitrage sur la source. |
| Parents directs différents, lien ambigu ou source sans géométrie valide | Relevé privé et instruction préalable. |
| Dessin propre ou reprise du principal | Six types usuels ; aucune GeometryCollection propre. |

Transformer en XY dans le SCR de stockage avant insertion. Ne pas inventer d’emprise ni déduire un lien d’une proximité. Préserver séparément les UUID des prestations, objets et associations. Prendre le BLOB de `v_emprises_associations`, jamais une union globale de dimensions différentes. Renseigner l’une des quatre origines existantes et la date effective de capture.

Les mesures simultanées décrivent le cliché, pas une ventilation par composant. Conserver la quantité déclarée et son unité. Le nombre de liens, les familles, les parties, les points et l’effectif distinct de prestations sont des indicateurs différents. Un cliché réalisé lors de la migration n’atteste pas l’état à la date historique de l’intervention : conserver les données sources et la justification dans le relevé privé.

Pour une base 912, `model.convertir_913` conserve les captures, même si les sources ont ensuite changé ou les composants ont été transférés. Pour 911, suivre les deux étapes documentées ; les incompatibilités que 912 refuse ne sont pas automatiquement résolues par le convertisseur 913.

## Conditions pour MIG-SQLITE-07C

Appliquer le [contrat 913](historique.md) et les [conditions d’écriture sous WSL](GEMAPI-SQLITE-INTEGRITE-01.md#conditions-décriture-de-mig-sqlite-07c). La référence qualifiée pour construire la cible est SQLite 3.45.1 avec SpatiaLite 5.1.0 sur connexion protégée. La réussite des tests applicatifs sur SQLite 3.53.4 ne lève pas la réserve sur l’écriture SQL native, reproduite sous Windows et sous Linux.

Après installation, fermer la connexion de création et rouvrir la base par `connect` avec un auteur actif pour les écritures métier. Ne jamais affecter `defer_foreign_keys`. Confier la fermeture de `_ecriture` et le commit à `transaction(db)`. Laisser les exceptions sortir du bloc pour annuler tout le lot.

Qualifier le constructeur sur lots fictifs avant toute reprise. Depuis une seconde connexion, exiger `_ecriture` vide, aucune ligne de `foreign_key_check` et `integrity_check` égal à `ok`. Comparer UUID, liens, géométries, mesures, dates et médias avant publication. Les formulaires différés restent exclus de l’édition des liens.
