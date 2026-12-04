# GEMAPI-QGIS-SQLITE-03 — Plugin et projet Montagny

Le plugin **0.8.9** ouvre le modèle **v0.8.0** dans `demo/montagny.sqlite`. Le QGZ conserve ses 33 couches métier, son fond OSM, ses 71 relations et sa mise en page `carto`. La recette a été exécutée le 4 décembre 2026 dans Ubuntu 24.04.5 sous WSL2. QGIS LTR 3.44.16, SQLite 3.45.1, SpatiaLite 5.1.0, GEOS 3.12.1 et PROJ 9.4.0 ont été chargés côté Linux. Les paquets signés ont été extraits dans un environnement isolé sans installation système. [SQLITE-01](GEMAPI-QGIS-SQLITE-01.md) · [SQLITE-02](GEMAPI-QGIS-SQLITE-02.md)

La branche part de `82ab92b84e462c4e1b38c7a040b4d70256950c49`. Le témoin PostgreSQL qualifié reste `032b288`, avec le plugin 0.8.8. Les fichiers CABBALR, le dépôt donneur et les branches permanentes sont hors périmètre.

## Écriture locale et usages du plugin

- Une seule implémentation du connecteur sert au plugin et au générateur. Elle charge SpatiaLite, vérifie le fichier et les contraintes de connexion, réserve l’écrivain avec `BEGIN IMMEDIATE`, inscrit l’auteur et l’instant, puis ferme le contexte avant le commit. Les erreurs immédiates et différées annulent l’opération. Le nom de l’auteur se règle dans le profil QGIS et reste distinct du technicien responsable. [Connecteur](../plugin/gemapi_app/spatialite.py)
- Les prestations conservent leurs UUID. La modification et la suppression comparent le jeton `date_modification` à celui lu à l’ouverture. L’édition vérifie aussi le rattachement attendu et calcule les candidats hydrographiques dans la transaction réservée. Les tests couvrent les dix rattachements, la saisie des dates, les photos, le changement de parent, la géométrie propre ou héritée, les refus d’intégrité et les conflits de révision. [Commandes des prestations](../plugin/gemapi_app/record.py)
- Les digues et leur repère sont créés et supprimés ensemble. Les commandes de digues et de sections AH vérifient la signature du support et les révisions. Une revalidation de section conserve les commentaires métier. Les essais couvrent un axe déplacé, une signature périmée, une FK différée et la relecture depuis une autre connexion. [Commandes métier](../plugin/gemapi_app/spatialite_operations.py)
- Le parcours IA lit les catalogues locaux, prépare le formulaire standard et attend l’enregistrement humain. La recette reproduit ce parcours avec une réponse simulée. La génération des PDF et la résolution de 215 enregistrements photographiques et des références distinctes des prestations ont été vérifiées. Les images restent des fichiers. [Tests du parcours du plugin](../plugin/tests/test_assistant_integration.py)
- Les quantités et surfaces déclarées restent décimales en texte. Le formulaire de prestation accepte la virgule ou le point et la recette conserve `2.500000000000000000001` jusque dans le rapport. La surface saisie nativement est vérifiée avec ses chiffres d’origine. Les champs QGIS `quantite_numerique` et `surface_ha_numerique` servent aux tris et filtres usuels, à la précision flottante de QGIS. Pour une comparaison à précision décimale arbitraire, utiliser la valeur textuelle convertie en décimal. Les champs métier restent lisibles en clair.

## Projet et vérification XML

Les 33 identifiants de couche métier, les 71 relations, les 12 filtres d’URI existants, les 10 actions et la mise en page existante ont été comparés au QGZ source. Le contrôle a parcouru les 250 copies d’URI, dont celles de l’arbre de couches, des widgets, des relations et de la destination GPS. Il ne reste aucune occurrence de fournisseur PostgreSQL, de service libpq, de `gemapi_demo` ou d’authentification ancienne dans le XML. Les symboles, expressions de présentation, formulaires, jointures et ressources de style embarquées ont été vérifiés. Les options de stockage des photographies pointent vers le dossier du projet. Les 44 configurations RelationReference, les 9 ValueRelation et les 8 ExternalResource sont présentes.

QGIS rouvre la copie dans un dossier avec espaces et accents. Les 71 relations sont valides et les couches cartographiques comptent 34 prestations ponctuelles, 33 linéaires et 33 surfaciques. Les deux colonnes géométriques de `troncons` sont lisibles sur des couches SpatiaLite distinctes. Les six vues métier conservent leurs projections. Dix-sept vues `qgis_*` ajoutent un FID entier et des types de rendu, y compris pour les dimensions vides. Les clés des relations restent les UUID. Le type MULTIPOLYGON de `sites_terrestres` reprend la contrainte de géométrie déjà présente. [Modèle](../model/spatialite/schema.sql) · [Recette de portabilité](../plugin/tests/test_mod_geom_project.py)

## Édition native et prototypes

Le projet utilise les groupes de transactions automatiques de QGIS. Au début d’une édition, le plugin ajoute le contexte d’auteur à **la connexion du fournisseur**, avant la première écriture métier. Il vérifie les FK, les déclencheurs récursifs et les CHECK, ferme le contexte avant le commit et le rouvre si la session continue. L’annulation et les points de sauvegarde sont pilotés par QGIS. Les tables métier qualifiées peuvent être éditées depuis QGIS Desktop sans utiliser un formulaire du plugin. Les essais couvrent la table attributaire, le formulaire natif, le widget de rattachement AH, la création d’un ouvrage géométrique, la modification de géométrie, l’enregistrement groupé, l’annulation par la pile QGIS et l’abandon d’une session. Une seconde connexion voit le dernier état validé et échoue à réserver l’écriture pendant la transaction native.

| Sonde | Résultat et décision |
| --- | --- |
| Digue orpheline | Une FK immédiate refuse l’ajout. Avec un système valide et sans repère, le commit du groupe est refusé. La base indépendante ne voit aucune digue et le contexte ne survit pas à l’annulation. Le booléen de `QgsVectorLayer.commitChanges()` peut néanmoins être vrai lors de ce refus. QGIS Desktop reçoit l’erreur du groupe et la session est rouverte. |
| Vue spatiale typée déclarée éditable | Dans la copie de test, QGIS a annoncé le FID **1** lors de l’ajout d’un mobilier dont le ROWID persisté était **6**. L’affectation erronée aurait pu toucher un enregistrement existant avant rechargement. Les vues cartographiques restent en lecture seule. Les fichiers distribués conservent les contraintes et la piste d’auteur. |
| Groupes à tampon d’édition | Le tampon ouvre la transaction fournisseur au moment du commit. Le crochet de début d’édition n’a donc pas accès à la connexion d’écriture nécessaire pour installer le contexte. Une connexion Python séparée ne peut pas partager le contexte privé d’une transaction SQLite. |

Deux pistes permettent d’aller plus loin sur les vues mixtes. La première est une correction du fournisseur QGIS pour renvoyer le FID inséré dans une vue, avec propagation du résultat du commit groupé à l’API de couche. La seconde est un stockage éditable typé par dimension qui demande une conception et une qualification séparées, avec maintien des UUID, relations et contraintes. La solution livrée utilise les tables sources pour l’édition native et les vues typées pour la carte. Les couches historiques des enfants de site étaient déjà en lecture seule. Les vues de prestations restent consultables et leurs actions ouvrent la fiche du plugin.

[Prototype et recette PyQGIS](../plugin/tests/test_mod_geom_project.py) · [Recette du ZIP dans QGIS Desktop](../plugin/tests/test_ah_sections_desktop.py) · [Transaction automatique QGIS 3.44](https://github.com/qgis/QGIS/blob/final-3_44_16/src/core/qgstransactiongroup.cpp) · [Tampon groupé QGIS 3.44](https://github.com/qgis/QGIS/blob/final-3_44_16/src/core/vector/qgsvectorlayereditbuffergroup.cpp)

## Reproduire la qualification

Utiliser le Python de QGIS avec `mod_spatialite`. Depuis la racine du dépôt sous WSL, définir `PYTHONPATH="$PWD:$PWD/plugin"` en conservant les chemins Python de l’installation QGIS. Les fichiers de recette créent leurs propres copies. Lancer les fichiers de tests PyQGIS dans des processus séparés pour isoler l’initialisation et la fermeture de Qt.

```sh
python plugin/tools/build_plugin.py
python -m model.spatialite.generer audits/montagny-verification.sqlite --demo
python tests/model/test_spatialite.py -v

export QT_QPA_PLATFORM=offscreen
python -m pytest -q plugin/tests/test_mod_geom_project.py
python -m pytest -q plugin/tests/test_assistant_integration.py
python -m pytest -q plugin/tests/test_edit_integration.py plugin/tests/test_ah_sections.py
DEMO_AH_PDFS=1 python -m pytest -q plugin/tests/test_demo_ah_reports.py
python -m pytest -q plugin/tests/test_package.py plugin/tests/test_qgis_native_ux.py
python plugin/tests/test_ah_sections_desktop.py
```

Les dix tests du modèle installent le schéma à neuf et vérifient les limites du protocole à écrivain unique, le rollback multitable, les mesures et la portabilité des photos. Les 261 tests du plugin, exécutés fichier par fichier, couvrent également l’IA simulée, la capture et l’accrochage, la gestion, les filtres par groupe et les exports. Le ZIP a été extrait dans un profil de recette Desktop et le manifeste comparé octet par octet aux sources.

Les deux rapports ont été rendus par le worker QGIS. La fiche détaillée est en A4 avec auteur accentué et deux photos. Le registre synthétique des 100 prestations réparties par année fait 17 pages A4. Poppler a extrait les textes accentués et confirmé les polices TrueType incorporées avec table Unicode. Le registre avec fond IGN a été testé avec accès à la Géoplateforme et sa première page a été rendue par Poppler pour vérification visuelle. Une sonde du worker sur un autre cadrage a produit des avertissements de tracé vectoriel de Poppler, avec extraction du texte et pagination conformes. Les tests des données et des cartes sans fond utilisent des données locales. L’exécution de la démonstration et des commandes métier ne dépend d’aucun serveur de données ni d’un environnement Docker.

Sur 25 exécutions locales, les médianes à chaud de la liste de gestion, du rapport complet avec géométries et de la proximité à 300 m étaient respectivement de **0,20 ms**, **98 ms** et **0,66 ms**. L’ouverture du QGZ a pris **5,7 s** pendant cette mesure. Ces mesures décrivent la machine WSL de recette et le jeu de 100 prestations.

| Artefact | SHA-256 |
| --- | --- |
| ZIP installable `plugin/dist/gemapi-app-0.8.9.zip` | `6b6490083dc21cb4c3b5dab7df669ffd600ba0cc528bbedfbbdd14c7354323c7` |
| `demo/montagny.sqlite` | `d13eadb477576e9bffc866831b629fe91ee58fcde1785e57f78f2dada65c2afe` |
| `demo/prestations_demo.qgz` | `79db0705eb6fe7d767fc3f7dd22c3999c1e9e227c6fe15a55440f57fe48e6b36` |

## Limites restantes

- La recette Windows sur une installation QGIS effective reste obligatoire avant diffusion générale. Elle doit inclure le chargement de SpatiaLite, les accents et chemins du projet déplacé, les verrous, le ZIP, les widgets et l’export PDF.
- L’édition native sous QGIS s’appuie sur les groupes automatiques avec le plugin actif. Les couches à géométrie mixte présentées par dimension restent des vues de consultation. Le témoin reproduit le défaut de FID et le signalement différent du commit différé dans QGIS 3.44.
- Les fonds OSM et IGN restent des services cartographiques distants. Le registre synthétique avec fond IGN dépend de sa disponibilité. L’assistant a été qualifié avec des réponses simulées. Les appels Mistral et la dictée réelle nécessitent leur propre clé et les périphériques du poste.
