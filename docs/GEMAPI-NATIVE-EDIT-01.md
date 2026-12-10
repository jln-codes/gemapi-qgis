# GEMAPI-NATIVE-EDIT-01 — Édition native du patrimoine

La livraison 0.9.3 ouvre la numérisation et les formulaires relationnels de QGIS pour douze familles. Les essais ont porté sur les écritures du fournisseur SpatiaLite dans deux bases neuves et une copie de Montagny. Les douze familles ont été créées, modifiées, enregistrées, relues par une seconde connexion et supprimées après libération des relations. Le modèle passe de 901 à **902**. Le ZIP et le QGZ forment une livraison avec la nouvelle base.

- [Extension installable 0.9.3](https://github.com/jln-codes/gemapi-qgis/blob/10bdead61a45368597e220e3f857ffdbb1ef14cb/dist/gemapi-qgis-0.9.3.zip) · [Dossier autonome Montagny](https://github.com/jln-codes/gemapi-qgis/tree/10bdead61a45368597e220e3f857ffdbb1ef14cb/dist) · [Projet de démonstration](https://github.com/jln-codes/gemapi-qgis/blob/10bdead61a45368597e220e3f857ffdbb1ef14cb/dist/prestations_demo.qgz)
- [Matrice des 67 couches, capacités avant et après, actions, formulaires et relations](GEMAPI-NATIVE-EDIT-01-couches.md)
- [Schéma canonique](../model/schema.sql) · [Dictionnaire régénéré](../model/dictionnaire.md) · [Diagramme du catalogue installé](../model/schema.svg)

## Point de départ et expérience sur le fournisseur

La branche de départ était alignée avec sa référence distante au commit `c98d75591c81fa9671dba442c06dfe500186ea05`, avec un arbre propre. Le QGZ 0.9.2 présentait 67 couches et 168 relations. Les vues cartographiques du patrimoine combinaient un verrou QGIS et les capacités de lecture du fournisseur. Les catalogues physiques, les observations et les photos annonçaient déjà des capacités d’écriture que le QGZ interdisait. Les référentiels fermés et les résultats calculés répondent à un autre besoin, détaillé dans la matrice.

| Source expérimentée sur une copie | Observation QGIS 3.44.15 | Décision |
|---|---|---|
| Table 901, colonne GEOMETRY, filtre de dimension et type dans l’URI | Couche valide mais WKB Unknown, sans rendu spatial utilisable. Le filtre ne donne pas au fournisseur un type de numérisation fiable sur une famille vide. | Écartée. |
| Vue typée SpatiaLite déclarée inscriptible, déclencheurs INSTEAD OF | Ajout annoncé et accepté. Le FID renvoyé valait 1 alors que le ROWID de la ligne insérée valait 7. Une opération ultérieure par FID pouvait viser une autre fiche. | Essai arrêté à cette incohérence d'identité. |
| Couche OGR sur la table, avec type imposé | Type spatial et capacités d’écriture exposés. La création du groupe par QgsTransaction ne fournit aucune transaction pour cette source SQLite. | Incompatible avec le contexte partagé des éditions natives. |
| Tables physiques, colonnes spatiales enregistrées et sources SpatiaLite directes | Type connu dès la création de la première fiche, FID égal au ROWID relu pour le même UUID, auteur présent et commit du groupe vérifié indépendamment. | Solution installée. |

Le fournisseur SpatiaLite de cette version utilise l’identifiant d’insertion de la connexion. Un insert indirect à travers une vue change la portée dans laquelle SQLite le tient à jour. [Code du fournisseur QGIS 3.44](https://github.com/qgis/QGIS/blob/release-3_44/src/providers/spatialite/qgsspatialiteprovider.cpp)

## Édition par famille

Pour chaque ligne ci-dessous, le protocole inclut ajout natif, commit, relecture externe, modification attributaire, annulation et suppression. Pour chaque famille cartographiée, il comprend aussi le redessin et la vérification des octets WKB enregistrés. La suppression d'un parent ayant une observation a été refusée. La suppression d’une observation ayant une photo a été refusée. La photo est une feuille de la relation.

| Famille | Couche à utiliser pour créer | Particularité |
|---|---|---|
| Digues | Tracés propres des digues | Ligne simple orientée sur la table digues. Le système est obligatoire. Les secteurs existants contraignent le redessin. |
| Sections AH | Sections AH | Ligne simple propre sur ah_sections.geom_reference, AH obligatoire. Auteur de validation proposé et instant UTC fourni à l’insertion. |
| Parties physiques | Lignes ou polygones | Rattachement et type contrôlés. Le catalogue permet l'édition des attributs. |
| Structures constitutives | Lignes ou polygones | Sélection du type, du support et des nomenclatures dans le formulaire. |
| Ouvrages hydrauliques | Points, lignes ou polygones | Les trois représentations partagent l'identité de la table physique. |
| Ouvrages particuliers | Points, lignes ou polygones | L’autonomie prévue par le modèle reste possible. |
| Équipements de mesure | Points | Une ou plusieurs composantes, type d'équipement obligatoire. |
| Cheminements | Lignes | Une ou plusieurs composantes. Type et parent contrôlés. |
| Végétation | Points, lignes ou polygones | Retrait et rétablissement de composantes vérifiés dans les trois dimensions. |
| Désordres | Points, lignes ou polygones | Cible exclusive, observations accessibles depuis la fiche. |
| Observations | Table Observations ou relation du parent | Formulaire attributaire, date, cible exclusive et relation vers les photos. |
| Photos des observations | Table Photos ou relation d’une observation | Fichier relatif dans photos/, observation obligatoire. La suppression porte sur l’enregistrement de la photo. |

Les six catalogues physiques des familles multidimensionnelles donnent accès aux attributs et aux enfants de toutes les fiches. Pour créer un objet exigeant une forme, choisir sa couche cartographique. Pour changer de dimension avec le même UUID, utiliser la fiche spécialisée lorsqu’elle propose le redessin. Les outils de sommets natifs modifient une géométrie dans la dimension de la couche.

Les vues Prestations restent consultables. Leur édition doit réunir en une transaction le choix de la cible, la capture ou la reprise de son emprise, l’origine, la date effective, les mesures historiques et la révision. Chaque vue n’expose qu’une dimension de ce parcours. Les commandes de création et de gestion de l’extension restent le point d’écriture. Les tronçons virtuels restent édités par intervalles métriques sur le tracé de la digue. Les représentations et regroupements calculés sont en lecture seule.

## Schéma, transactions et présentation

Les digues et les sections utilisent leurs lignes physiques existantes. Huit familles disposent désormais d’une colonne spatiale par dimension autorisée. Un CHECK exige exactement une colonne renseignée. Les colonnes MULTI acceptent une ou plusieurs parties. La colonne virtuelle geometry expose la forme métier. Le témoin multi_explicite conserve la distinction entre une géométrie simple et une géométrie multiple explicitement fournie avec une seule composante. Une première numérisation native en une partie fournit une forme métier simple. Les données géométriques de chaque objet sont stockées une seule fois.

Les sources cartographiques sélectionnent leur colonne physique et filtrent les lignes où celle-ci est renseignée. Les écritures spécialisées par UUID répartissent la forme sur les colonnes autorisées dans la même opération. Les recherches utilisent les index des colonnes physiques. Le catalogue installé compte 48 tables du modèle, 31 colonnes spatiales enregistrées, 26 index spatiaux et quatre vues spatiales enregistrées. Les 184 relations QGIS incluent 16 liens supplémentaires pour saisir les observations depuis les différentes représentations d’un même parent. Les identifiants des couches existantes sont conservés.

Le plugin initialise l’auteur sur la transaction du groupe SpatiaLite, avec contrôles des FK, des déclencheurs récursifs et des CHECK. L’enregistrement et l’abandon libèrent le contexte. Un second écrivain est refusé pendant l’édition. Les fiches spécialisées demandent de terminer l’édition native en cours et gardent leur contrôle de révision. En cas de refus, QGIS conserve le diagnostic du fournisseur et le plugin signale les refus de commit groupé dans la barre des messages. Vérifier l’état du groupe avant de corriger ou d’abandonner.

Les formulaires regroupent fiche, rattachement, traçabilité et enfants selon la famille. Les widgets QGIS présentent les référentiels, les parents et les dates. L’UUID est généré à la création. L’auteur, les horodatages et les révisions techniques sont protégés. Dans le formulaire photo, choisir un fichier du répertoire photos/ du projet. Les bases 901 requièrent leur ancienne édition. La 0.9.3 travaille sur le modèle 902 et ne convertit aucune base personnelle.

La recette graphique a révélé un refus propre au formulaire. QGIS 3.44 recherche littéralement « NOT NULL » dans la définition SQL de chaque champ. Il attribuait cette contrainte à date_modification en lisant le test de validité de julianday, alors que le déclencheur renseigne le champ après l’ajout. Le CHECK 902 vérifie maintenant le type réel renvoyé par julianday. Les dates invalides restent rejetées et la nullabilité exposée au formulaire correspond au contrat. Le projet fournit aussi des valeurs initiales UTC aux champs de création et de validation, ainsi qu’une valeur entière au widget de validation. [Lecture des contraintes par le fournisseur](https://github.com/qgis/QGIS/blob/release-3_44/src/providers/spatialite/qgsspatialiteprovider.cpp#L832)

## Qualification Linux

Environnement utilisé : QGIS Desktop et PyQGIS 3.44.15-Solothurn, Python 3.12.3, SQLite 3.45.1, SpatiaLite 5.1.0.

| Épreuve | Vérification |
|---|---|
| Fournisseur QGIS sur bases vierges 2154 et 3950, puis copie de Montagny 2154 | 22 sources par projet, soit 66 parcours. Parent et enfant dans la même transaction, identité FID/UUID, auteur, modification, rollback, suppression sous contraintes, relecture externe, intégrité, libération du contexte et réouverture. [Recette automatisée](../plugin/tests/qualifier_native_edit.py) |
| Contraintes géométriques | Tentatives de formes absentes, vides, invalides, de dimension ou de SRID interdits. Conservation de la géométrie lors d’une modification attributaire. Droits des parents et des suivis vérifiés en base. [Contrôles du modèle](../tests/model/test_simplification_901.py) |
| Constructeur et projet | Dix SCR de stockage, validité des couches et relations, projet déplacé, sélection et opérations approfondies en 2154, 3946 et 3950 avec affichage en 4326. Premier contour et premier bassin vérifiés via le fournisseur. [Contrôles des projets](../plugin/tests/qualifier_projets_901.py) |
| Prestations et rapports | Mesures historiques préservées. Le PDF de fiches produit 24 pages pour 24 prestations illustrées et signale les 20 références introuvables. Les 85 références valides couvrent les cinq formats. Rapports des 161 observations et des cinq secteurs produits. Une page de fiche avec carte et photos et la page des secteurs ont été examinées après rendu. |
| ZIP installé | Construction CC50 en profil vierge, deux démonstrations indépendantes, relations valides, collecte après fermeture. Les modules utilisés pour cette épreuve proviennent de l’archive. |
| Reconstruction Montagny | Comparaison bidirectionnelle des 48 tables, sur toutes les colonnes du témoin 901, y compris les géométries binaires, les révisions, les emprises et les mesures. Aucun écart. Contrôle des FK et de tous les index spatiaux. Les cinq JPEG sont conservés. [Comparateur](../tests/model/compare_native_montagny.py) |

| Produit | Octets | SHA-256 |
|---|---:|---|
| ZIP installable | 4 297 936 | `4beae5c8577b7bf92f5d8cbc42b9331425c07fc83e1a34bdbfad87a48bfeb4b8` |
| QGZ autonome | 167 312 | `04a20c95a4152168996b4446b5d2818b5a37c5c51017745d21f99592ff6863f7` |
| Base Montagny 902 | 3 579 904 | `f6cc60b5ae54ecec5eff36d7848ff89b4e3a273e1e45c91c1df2854045fd7802` |

La base 901 utilisée pour la comparaison porte le SHA-256 `38dfc28030dab2d40b125271ac21fa592b8e34d2e754554764a54c60be8ff0c9`. Le modèle 902 modifie le stockage physique et explique la nouvelle empreinte.

Les 110 tests de la suite unitaire exécutée ont réussi. Les essais de non-régression incluent un enregistrement natif relu sur les treize sources déjà éditables de Montagny (territoire, patrimoine, techniciens, prestataires et référentiels administrables). Le test du gestionnaire de démo rejoue la mise à jour 0.9.2 vers 0.9.3 avec les deux véritables ZIP, trois rechargements, des fournisseurs ouverts, une interruption et une fermeture normale. L’essai d’identité contrôle 71 actions du QGZ et ouvre les interfaces de suivi, de secteurs, de prestations, de rapports et d’assistant. Les essais de l’assistant emploient des réponses simulées.

Le test graphique utilise QGIS Desktop sur écran virtuel X11. Il active le crayon, clique sur le canevas en EPSG:4326, remplit le formulaire d’un ouvrage particulier et enregistre le point dans la base EPSG:3950. La connexion indépendante retrouve les coordonnées calculées séparément par GDAL/PROJ. Depuis la fiche de l’ouvrage, le widget relationnel natif ouvre la saisie de la visite. Depuis la visite, le même parcours ouvre le formulaire photo. La jointure indépendante retrouve le chemin relatif du JPEG à travers les deux UUID. Cette recette automatisée couvre ce parcours graphique précis. La manipulation manuelle des autres formulaires reste ouverte à la recette du gestionnaire.

Le point enregistré est à X = 1 678 495,9565 m et Y = 9 200 034,3645 m en CC50. La différence avec la transformation témoin est inférieure à 0,02 m. [Ouvrage numérisé](recette-native/formulaire-ouvrage.png) · [Visite depuis la relation](recette-native/formulaire-visite.png) · [Photo de la visite](recette-native/formulaire-photo.png)

Pour reproduire cette recette Linux dans un nouveau dossier, depuis la racine du dépôt :

```sh
xvfb-run -a /usr/bin/python3 plugin/tests/qualifier_native_desktop.py \
  dist/gemapi-qgis-0.9.3.zip audits/recette-desktop-093
QT_QPA_PLATFORM=offscreen /usr/bin/python3 plugin/tests/qualifier_native_edit.py dist
```

La reconstruction dans un clone propre des sources au commit `a131a51` reproduit les douze fichiers de dist/ octet pour octet, y compris le ZIP. Les références distantes development et main examinées pointaient toutes deux vers `e83b086bb47a1ca29fe9203ba9f87a819c2a0864`, ancêtre de la branche livrée. Une promotion par avance rapide était donc possible sur ces deux références.

## Recette interactive du gestionnaire

1. Installer le ZIP dans un profil QGIS Desktop vierge, activer gemapi-qgis et choisir **Ouvrir la démo**. Refaire ensuite les essais dans une base vierge en CC50.
2. Choisir **Ouvrages particuliers (points)**, activer le crayon, ajouter un point, donner une désignation et enregistrer. Rouvrir la table et retrouver la fiche par son UUID.
3. Déplacer le point avec l’outil de sommets. Enregistrer et rouvrir le projet. Modifier ensuite la désignation et abandonner pour vérifier sa valeur précédente.
4. Depuis la fiche du parent, ajouter une observation puis une photo située dans photos/. Enregistrer et rouvrir la fiche. Vérifier le fichier après déplacement du dossier de projet fermé.
5. Essayer de supprimer le parent référencé. Vérifier le refus, puis supprimer successivement la photo de la visite, la visite et le parent. Pour une végétation multipartie, modifier un attribut et vérifier la conservation de chaque partie.
6. Modifier le SCR d’affichage, refaire une capture et contrôler ses coordonnées dans le SCR de la couche. Vérifier un rapport de prestation avec photos et un cas de photo manquante.

La qualification Windows reste à effectuer sur un poste Windows réel. La promotion prévue après validation interactive est un fast-forward vers development puis vers main, après nouvelle vérification des ascendances au moment de la promotion.
