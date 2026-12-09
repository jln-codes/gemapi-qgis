# Transmission au chantier PostgreSQL — unités administratives et suivi

L’édition SQLite 903 déplace la catégorie sur l’AH, calcule les surfaces des stockages et rend l’urgence obligatoire. Le modèle garde les identités, les FK métier, l’historique des prestations et la table administrative AH sans géométrie. Le schéma SQLite et les fixtures Montagny constituent les références exécutables de cette livraison.

## Reprise des données

| Attribut | Contrat SQLite 903 | Opération à préparer sur PostgreSQL |
| --- | --- | --- |
| `ah.categorie` | `TEXT` facultatif, sans défaut. Attribut de l’unité administrative. | Ajouter le champ, renseigner la catégorie effective sur chaque AH, faire relire les ambiguïtés puis retirer `ah_stockage.categorie` lorsque les consommateurs utilisent le nouveau contrat. |
| `ah_stockage.surface_ha` | `REAL GENERATED ALWAYS AS (ST_Area(geom)/10000.0) VIRTUAL`. Le polygone XY est obligatoire, valide et dans le SCR de stockage. | Utiliser une vue ou une colonne générée adaptée à la version PostgreSQL/PostGIS déployée. Exposer un nombre en hectares. Retirer les opérations de saisie de la surface. |
| `observations.urgence_id` | FK `TEXT NOT NULL DEFAULT 'RefUrgence:99'` vers `urgences.id`. | Vérifier le référentiel, remplacer uniquement les NULL, puis installer le défaut et l’obligation. L'omission à l'insertion applique le défaut. Une valeur NULL explicite est refusée. |

Avant la migration institutionnelle, produire par AH un inventaire des stockages, des catégories distinctes renseignées, des catégories vides et des formes. Conserver un relevé des quantités et des surfaces déclarées d’origine. Les imports et exports doivent documenter le référentiel de projection et l’unité de mesure. Le contrôle suivant donne les unités à arbitrer par le gestionnaire. Il convient aussi de lui présenter les valeurs vides, les catégories de graphies différentes et les affectations partielles avant la mise à jour.

```sql
SELECT ah_id, count(*) AS stockages, count(categorie) AS renseignes,
       count(DISTINCT categorie) AS categories
FROM ah_stockage GROUP BY ah_id
HAVING count(DISTINCT categorie)>1 OR count(categorie)<>count(*);
```

Dans la fixture fictive, chacun des cinq AH possède un seul stockage avec catégorie renseignée. Les cinq valeurs ont été reprises par UUID du parent (deux RC, trois ZEC). Les cinq géométries d’origine sont conservées. Les onze urgences NULL ont reçu le code « Indéfini ». Les 150 autres valeurs et les révisions d’origine ont été préservées à la reconstruction. Pour une base institutionnelle, effectuer les transformations sous une transaction de migration tracée, sur une copie de qualification, avec contrôles par UUID avant mise en production.

## Géométrie et agrégation

Calculer l’aire plane du polygone valide dans un SCR projeté métrique adapté au territoire. Diviser les mètres carrés par 10 000. Dans l’édition SQLite, les dix SCR de stockage utilisent le mètre. Sur PostgreSQL, vérifier le SRID et transformer explicitement les coordonnées si le contrat local autorise une géométrie en degrés. Le total de l’AH est la somme des aires individuelles. Un recouvrement de deux stockages contribue aux deux termes de cette somme. Un AH sans stockage affiche zéro hectare. Cette valeur ne renseigne ni un volume hydraulique ni une surface d’union.

La catégorie participe à la traçabilité des modifications de l’AH. Le stockage garde la traçabilité de sa géométrie et de son parent. Les modifications, créations et suppressions sont visibles sur les calculs dès leur prise en compte dans la transaction qui les lit. Une autre connexion lit la dernière version validée, conformément à son isolation.

## Vues et consommateurs

Les membres d’une unité sont identifiés par la paire famille et UUID, à partir des FK des tables métier. Les digues rattachent leur propre tracé et leurs tronçons au SE. Sections, ouvrages et stockages rattachent leurs descendants à l’AH. Le suivi inclut les objets secondaires, le suivi direct et les observations des désordres. Les familles de géométrie sont des représentations d’un objet. Le calcul part de la table métier unique. Les objets autonomes et les objets d’autres unités restent dans leurs propres périmètres.

La vue `v_patrimoine_administratif` expose unité, UUID d’unité, famille et UUID de la composante structurante, famille et UUID de l’objet descendant. `prestations__ah` projette cette même appartenance. Dans Montagny, la vue historique retournait 28 prestations directes, la nouvelle en retourne 36. Les anciennes paires de rattachement conservent leur identifiant synthétique. Le rattachement éditable d’une prestation demeure son parent réel.

Mettre à jour le dictionnaire, les schémas de validation API, les opérations de création et de modification, les listes et les rapports. Lire la catégorie depuis l’AH même lorsque plusieurs stockages sont présents. Un client qui envoie encore une surface libre ou une catégorie par stockage doit être adapté avant bascule. Aligner le défaut d’urgence des formulaires et des importateurs. Tester les sommes après réaffectation, suppression, modification de géométrie et annulation. Recouper les compteurs par un parcours indépendant du graphe et vérifier le comportement des caches après COMMIT.

Le lot SQLite ne modifie aucun fichier du dépôt PostgreSQL. Le choix du type numérique de l’API, de la représentation physique de la surface, du traitement des catégories ambiguës et des identifiants des vues de synthèse reste à qualifier dans le chantier PostgreSQL.

Pour les futurs parcours hiérarchiques, conserver le contrat de lien direct (famille et UUID à chaque extrémité) indépendamment de la présentation des fiches. Le parcours des indicateurs SE et AH est partagé. Les arcs supplémentaires vers les photographies et depuis les autres racines pourront réutiliser cette représentation. Un objet autonome conserve son identité et peut devenir un point de départ même sans ascendant.

## Contrôles de référence

Le contrôle indépendant remonte les FK depuis chaque objet des 15 familles concernées et confronte chaque tuple unité, composante et objet à la vue descendante. Il retrouve les 328 tuples de Montagny et les 10 328 tuples après ajout de 5 000 observations sur une digue et de 5 000 sur un stockage. Un second contrôle confronte les paires AH et prestation à la vue de synthèse. Les tests exercent aussi deux stockages superposés, leur réaffectation, une modification géométrique et une suppression annulée puis validée, sur dix bases neuves. Après chaque scénario, SQLite retourne `ok` pour l’intégrité et zéro violation de FK. [Script de qualification](../tests/model/qualifier_administratif_903.py)

Avec SQLite 3.45.1 et SpatiaLite 5.1.0, les 62 liens descendants de la vue utilisent des colonnes disposant chacune d’un index dont elles sont la première clé. La requête groupée du tableau de bord est mesurée sur la même connexion, par médiane de sept lectures après échauffement, hors rendu QGIS. Pour la vue de prestations des cinq AH réunis, le groupement lisait 28 prestations directes en 1,27 ms sur 902 et 36 prestations directes ou indirectes en 17,49 ms sur 903. Ces durées correspondent aux deux périmètres fonctionnels successifs du calcul. Les résultats détaillés pour une fiche SE et une fiche AH comprennent le nombre d’objets réellement agrégés. [Mesures SQL](recette-formulaires-02/modele.json)

Les rapports filtrés sur chacun des cinq AH produisent exactement les UUID de `prestations__ah`. Une prestation rattachée à un cours d’eau et placée sur l’extrémité d’une section reste exclue du rapport de cet AH. Une modification du tracé hydrographique conserve la géométrie, la révision de la section et la capture de prestation. La synthèse des 100 prestations et la fiche PDF d’une prestation rattachée à un objet secondaire ont été exportées. Les contrôles vérifient aussi le découpage transactionnel des tronçons, les mesures multiparties, les quantités décimales du bilan de digue et l’export PDF du bilan. [Contrôle des rapports AH](../plugin/tests/test_demo_ah_reports.py)

Sur une copie 903 ouverte avec QGIS Desktop 3.44.15, la recette automatisée a créé une digue de 1 000 m dans l’éditeur spécialisé et modifié son commentaire. Le dessin a été fourni au dialogue sous forme de géométrie QGIS. Les deux tronçons ont conservé leurs UUID après allongement de la digue à 2 000 m et revalidation des bornes. Une tentative de chevauchement a laissé le découpage intact. L’action métier de visite a enregistré l’urgence « Indéfini ». Une connexion indépendante a relu chaque écriture et confirmé l’intégrité SQLite, les FK et la fermeture du contexte transactionnel. Les quatorze tests ciblés du service d’écriture des prestations ont également réussi. [Tests d’intégration des écritures](../plugin/tests/test_edit_integration.py)

## Échanges bureau-terrain

La collecte QField qualifiée continue d’utiliser son propre paquet Montagny 902. Les prestations, UUID, références photographiques et parents physiques conservent leurs contrats dans 903. Un futur lot d’échange devra qualifier son importateur avec la version de destination, reconstruire le catalogue terrain à partir de cette version et vérifier les captures historiques dans une copie indépendante. L’urgence obligatoire concernera une éventuelle collecte d’observations. Les tableaux de bord et les surfaces de synthèse sont des lectures du poste de bureau. [Qualification du prototype QField](GEMAPI-QFIELD-01.md)
