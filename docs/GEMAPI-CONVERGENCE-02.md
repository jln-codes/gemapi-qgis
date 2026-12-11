# GEMAPI-CONVERGENCE-02 — Modèle 900 et édition QGIS

## Références et responsabilités

La branche `feat/gemapi-schema-08b` part de la consolidation documentaire `e159396e`. La comparaison porte sur la distribution INIT-06 de `d66cabe`, extension 0.8.16, et sur le contrat physique définitif 08B. Le vérificateur documentaire a été exécuté avant la transposition. Les ressources patrimoniales de référence et les critères de convergence figurent dans [le contrat 08B](modele-physique/SCHEMA-PHYSIQUE-08.md) et [l’audit initial](modele-physique/README.md).

| Intervenant | Responsabilité |
|---|---|
| Coordination | Schéma SQL canonique, transaction et capture des prestations, formulaires de suivi, sélecteurs, assistant, intégration Git et examen de la livraison |
| Contrôle indépendant | Comparaison du catalogue réellement construit avec 08B, épreuves des contraintes, rapports, bilan par secteur et inspection visuelle des PDF |
| Reconstruction et distribution | Correspondances de Montagny par UUID, comparaisons indépendantes, reproductibilité, assemblage du ZIP, profils isolés et cycle de vie |
| QGIS Desktop | Gabarit, relations, actions, formulaires du patrimoine, axes et secteurs, recette interactive des éditions et relectures SQLite |

## Catalogue installé et écritures

Les 49 tables STRICT comprennent 454 colonnes, 48 clés primaires, 22 unicités hors PK, 112 clés étrangères, 248 CHECK et 133 obligations NOT NULL explicites. Deux FK techniques sont différées. Les 21 nomenclatures totalisent 259 valeurs actives. Les 23 colonnes spatiales enregistrées comprennent trois colonnes techniques de typage. Le projet exploite 30 vues géographiques enregistrées en lecture seule et 18 index R-tree. Les relations QGIS couvrent aussi les catalogues et les représentations par dimension d’un même objet. [Comparaison détaillée avec le catalogue 08B](qualification-c1.md) · [Dictionnaire installé](../model/dictionnaire.md) · [Diagramme Mermaid](../model/schema.mmd) · [Diagramme PDF](../model/schema.pdf)

Le stockage accepte EPSG:2154 et EPSG:3942 à 3950. La base conserve son identifiant d’application et porte `user_version=900`. Le constructeur paramètre le schéma unique. Les écritures SQL utilisent le contexte d’auteur et la clôture transactionnelle. Le contrôle final du découpage accepte les lacunes et les bornes communes. Chaque secteur suit le sens et la longueur du tracé propre de la digue. Une reprise du tracé avec secteurs existants exige la revalidation du découpage dans la même transaction.

Les six familles dotées d’une colonne version l’utilisent comme jeton de concurrence. Pour les ouvrages hydrauliques, l’éditeur compare la date de modification monotone du modèle dans le prédicat SQL. Une seconde connexion vérifie la conservation des formes multiples et le refus d’une révision périmée.

La prestation enregistre sa propre emprise et sa date de capture, y compris si le dessin provient du patrimoine. Une modification attributaire conserve le cliché et son horodatage. Le changement de parent, la recapture explicite et le redessin sont contrôlés, avec vérification de la révision. La quantité déclarée reste indépendante de la mesure. La recette a exercé les treize cibles de prestation, les douze cibles de suivi, les visites directes et les visites sur désordre depuis des connexions indépendantes.

La recette Desktop a révélé qu’une écriture SQL directe pouvait conserver un polygone auto-intersecté dans certaines familles à géométrie facultative. Les gardes du schéma vérifient désormais la validité et la non-vacuité de toute forme fournie dans ces familles et pour un désordre. L’épreuve rejoue le cas négatif sur les sept familles et sur les trois SCR métier. Le test des formulaires parcourt également les 30 couples famille–support et les deux possibilités d’autonomie. [Test des écritures et des emprises](../tests/model/test_suivi_900.py) · [Test des secteurs](../tests/model/test_secteurs_900.py) · [Test des sept familles](../plugin/tests/test_linked_contract.py)

## Reprise de Montagny

La référence INIT-06 est accessible dans Git sous le chemin `d66cabe:dist/montagny.sqlite`. Son SHA-256 est `d3a2316231c0ca2c6347433dbc677c092eae39e482fd0af9b1571536eb94df7e`. La reprise conserve les 621 identités comparées, dont les 105 cours d’eau, 64 communes, cinq digues, cinq AH, cinq sites, 100 prestations, 100 désordres et 161 observations. Les dix anciens tronçons deviennent des parties physiques. La partie Tron-07 devient un talus, sur la foi du dessin et du rôle décrits dans la correspondance. L’escalier rejoint les cheminements avec son UUID et sa visite.

Le SHA-256 de la nouvelle base est `d282e3547e13cf1b8425c8cd17cae13a92391f47126de6b50a9770596c22ada9`. Deux reconstructions sur Linux donnent cette même empreinte. Les cinq tracés propres et les cinq intersections complètes de section AH ont été contrôlés géométriquement. Trois structures constitutives et cinq secteurs analytiques illustrent le fonctionnement avec huit nouveaux UUID. Les 88 formes propres et les douze reprises de forme sur parent ont deux provenances explicites. La reprise des douze formes concerne dix végétations, un panneau et un cheminement. La reprise est datée du 6 décembre 2026 à 22:57:04.095026 UTC. Le scénario conserve séparément la date historique de l’intervention. Les cinq JPEG, les cinq lignes photos de visite, les 85 références de prestation résolues et les vingt absences intentionnelles font partie des éléments comparés. [Décisions par objet, dates et méthode de comparaison](reconstruction-montagny-900.md)

## Qualification fonctionnelle

Le projet comprend 80 couches et 179 relations. Les limites territoriales conservent leur édition native. Les actions des vues typées et des catalogues écrivent par UUID dans les tables physiques. Le formulaire de suivi s’ancre à la couche, à la base et à la révision consultée. Le contrôle en Desktop a notamment exercé le signalement, la visite directe ou sur désordre, l’ajout puis la modification d’une photo et le refus d’un découpage chevauchant. [Projet, familles et parcours d’édition](projet-qgis-900.md)

Les réponses simulées de l’assistant vérifient la résolution locale, l’ambiguïté, les dates, les UUID et la confirmation de la saisie. Les familles sans géométrie peuvent être recherchées par nom. Une capture de prestation sur un parent sans forme requiert un dessin. La présélection utilise les index spatiaux du SCR de stockage et distingue le tracé physique du repère hydrographique.

Les fiches, la synthèse, le relevé des visites et le bilan des secteurs ont été produits hors ligne. Les images des PDF rendus ont servi au contrôle des cartes, des cinq proportions photographiques et du message de photo indisponible. Le contrôle indépendant a comparé 38 pages après rasterisation Poppler. Les 14 pages de synthèse, visites et secteurs concordent au pixel avec les témoins. Sur les 24 fiches, seule la légende « Sans fond cartographique » diffère. Les onze visites directes ont été rapprochées de leurs lignes en base. Le redécoupage d’une digue témoin redistribue les longueurs et les points entre secteurs en conservant le total global des événements distincts. [Épreuves, valeurs attendues et procédure PDF](qualification-c6-rapports.md)

## Résultats de non-régression

| Épreuve | Résultat et preuve |
|---|---|
| Catalogue reconstruit après correction des géométries | Dix bases neuves relues indépendamment. Les dix passent les contrôles de métadonnées, contraintes, référentiels, R-tree et intégrité. Dossier local `audits/GEMAPI-CONVERGENCE-C1/controle/serie-900-corrigee/`. |
| Écritures natives SpatiaLite | Dix tests historiques portés sur une copie de la démonstration. Auteur, collisions d’UUID, erreurs différées, concurrence, rollback, protection des mesures, révisions et contrôle par le fournisseur QGIS vérifiés. |
| Emprises et supports | Créations sur 13 cibles, 24 observations de test par projection, relecture après changement de parent, recapture explicite, refus d’écriture périmée. Témoins en 2154, 3946 et 3950. |
| Sources hydrographiques | Comparaison des géométries et identités avec les GeoPackage de Montagny, sens des rives et des axes de bornage, confluences et intersections des sections contrôlés sur la base reconstruite. |
| Sélections, assistant et formulaires | 64 tests de résolution de réponses simulées et de validation, 29 scénarios de dialogue Qt, 55 tests de validation, de recherche longitudinale et de voix. Les tests de proximité comparent l’index aux distances calculées directement sur la géométrie. |
| Widgets et projet | Quatre affectations erronées du widget de date de capture ont été corrigées. Le contrôle final examine l’appartenance de chaque widget RelationReference à sa FK, l’analyse des expressions d’affichage et les champs calculés. |
| Rapports | Les 24 fiches témoins couvrent les 20 absences et les 5 formats photographiques. Les visites incluent toutes les 161 observations de Montagny. Les cinq bilans de digue comprennent trois digues sans secteur. |

Les scripts historiques strictement consacrés à la mise à niveau INIT-02 ou aux anciennes étapes de constitution de Montagny s’exécutent sur leur version et leurs données témoins d’origine. Pour la version 900, la comparaison UUID, les contrôles de géométrie, le test des sections et les vérifications du projet remplacent les assertions devenues sans objet sur les dix anciens tronçons, la famille Mobilier, une prestation sans forme et les anciens nombres de couches et de relations. Le module de reconnaissance distingue une base 800 identifiée d’une base étrangère. La relecture des anciennes bases personnelles relève de l’extension 0.8.16.

## Environnement et réserves

La recette Linux utilise QGIS Desktop 3.44.15, SQLite 3.45.1, SpatiaLite 5.1.0, GEOS 3.12.1 et PROJ 9.4.0. Les contrôles hors ligne utilisent les fonds locaux ou le mode cartographique sans fond. Le service distant de l’assistant est simulé. Le poste Windows réel reste à qualifier, en particulier la libération des fichiers SQLite et des images pendant le nettoyage. Une base vierge ouverte en lecture seule peut déclencher le dialogue QGIS des sources indisponibles pour certaines vues géographiques vides. Les tables présentes restent consultables et le panneau conserve son mode métier en lecture seule. [Procédure et limites de qualification du produit](qualification-c7.md)

Les calculs de quantité groupent les déclarations par unité et conservent leur précision décimale. Un contrôle sur un PDF rendu relit exactement `2.300000000000000000000000000030 kg` après une addition de valeurs signées à des exposants différents. Les 320 m de l’autre unité sont comptés séparément. Pour les nombres extrêmes qui nécessiteraient d’imprimer plus de 10 000 chiffres, le rapport donne la somme sous forme d’expression décimale exacte. Les dates, dessins ajoutés et classements propres à la démonstration sont documentés comme éléments du scénario fictif. La conversion du SCR d’une base personnelle existante et sa migration automatique depuis le modèle 800 restent hors du produit.

## Sources de la livraison

| Lot | Commits et périmètre |
|---|---|
| C1 | `b366cb9` — transposition 08B et contrôle indépendant |
| C2 | `d99617c` et `d6dda4d` — secteurs orientés et validité des formes |
| C3 | `5302935` et `d6dda4d` — emprises obligatoires, provenance, relecture et concurrence |
| C4 | `8e6de19` — sources de reconstruction et comparaison à la référence INIT-06 |
| C5 | `23f1b59` — interfaces patrimoniales, actions, suivi et gabarit QGIS |
| C6 | `f7c04b7` — recherches, gestion, assistant et quatre rapports |
| C7 | `c8334a4` — assemblage à partir des sources, ressources embarquées et contrôles du produit |

Les corrections issues des contrôles transversaux ont été intégrées aux commits `5d18267` (concurrence et référence de démonstration) et `92077ab` (quantité décimale et recettes d’installation). Le clone local propre de reconstruction part de `92077ab2a38f142e8bbc596e7f3f389570a0ae79`.

## Produits et preuves

| Produit | Emplacement dans le dépôt ou le poste de recette |
|---|---|
| Extension 0.9.0 | [ZIP installable](https://github.com/jln-codes/gemapi-qgis/blob/93a3a12fa0353db02fe718145a943c04b5db197f/dist/gemapi-app-0.9.0.zip), 4 264 800 octets et 63 entrées. SHA-256 `ded69f743ed57ca4b703f707ea5df2e592756ecb573bd0877a7d3e5b59f9263c` |
| Projet de démonstration | [QGZ de Montagny](https://github.com/jln-codes/gemapi-qgis/blob/93a3a12fa0353db02fe718145a943c04b5db197f/dist/prestations_demo.qgz), [base 900](https://github.com/jln-codes/gemapi-qgis/blob/93a3a12fa0353db02fe718145a943c04b5db197f/dist/montagny.sqlite) et [cinq photos](https://github.com/jln-codes/gemapi-qgis/tree/93a3a12fa0353db02fe718145a943c04b5db197f/dist/photos). L’archive interne du ZIP restitue ces sept fichiers à l’identique. |
| Démonstration autonome reconstruite | [Archive Montagny 0.9.0](../audits/GEMAPI-CONVERGENCE-C7/Montagny-0.9.0.zip), 7 369 275 octets. SHA-256 `788689a5234d9ae6e6a5bbe0c90ebcb7141d8fead3d38e7fbdfaed13c7b00429`. L’extraction a été comparée fichier par fichier au produit du clone propre. |
| Projet de recette métier et 14 captures | [Dossier de recette C5](../audits/GEMAPI-CONVERGENCE-C5/recette-isolee/) et [projet d’essai autonome](../audits/GEMAPI-CONVERGENCE-C5/recette-isolee/Projet-recette-C5.zip) |
| Dix projets vierges ouvrables | [Dossier des projets de recette](../audits/GEMAPI-CONVERGENCE-C7/projets-de-recette/). Chaque sous-dossier EPSG contient un QGZ, une base et son répertoire photos. Les dix projets ont été ouverts et comparés au gabarit. [Archive des dix projets créés depuis le ZIP installé](../audits/GEMAPI-CONVERGENCE-C7/Projets-vierges-900.zip). |
| PDF issus du profil installé hors ligne | [24 fiches cartographiques](../audits/GEMAPI-CONVERGENCE-C7/rapports-finaux/PDF/fiches.pdf) · [Synthèse](../audits/GEMAPI-CONVERGENCE-C7/rapports-finaux/PDF/synthese.pdf) · [Visites](../audits/GEMAPI-CONVERGENCE-C7/rapports-finaux/PDF/visits.pdf) · [Bilan des secteurs](../audits/GEMAPI-CONVERGENCE-C7/rapports-finaux/PDF/sectors.pdf) |
| Spécifications et reproduction | [Contrat et huit diagrammes](modele-physique/README.md), [procédure du constructeur](../model/README.md), [preuves d’installation](qualification-c7.md). Les répertoires de recette sous `audits/` sont locaux. Les scripts et rapports versionnés permettent de les recréer. |

## Bilan C1 à C7

| Lot | État | Critère de passage constaté |
|---|---|---|
| C1 — catalogue | Terminé et qualifié | Les dix constructions neuves concordent avec 08B. Les contrôles de contraintes, de métadonnées et d’intégrité passent sur chacune. |
| C2 — patrimoine et secteurs | Terminé et qualifié | Supports, autonomie, accès par UUID, validité des formes, bornes, lacunes et revalidation d’un tracé vérifiés. Les écritures périmées sont refusées. |
| C3 — prestations historiques | Terminé et qualifié | Provenances, forme obligatoire, mesures, changement de parent, recapture et absence d’effet rétroactif vérifiés par relecture indépendante. |
| C4 — Montagny | Terminé et qualifié | Comparaison par identité, aucun orphelin et aucun écart inexpliqué. Les créations et les arbitrages fictifs sont identifiés. |
| C5 — projet et interfaces | Terminé et qualifié sous Linux | CRUD des sept familles, formes multiples, nouvelle implantation sur base vierge, limites natives, repérage, suivi et pièces jointes exercés dans QGIS Desktop. |
| C6 — assistant et rapports | Terminé et qualifié sous Linux, assistant simulé | Validation des treize catalogues, attribution par UUID et contrôle visuel des quatre sorties PDF du ZIP installé. |
| C7 — distribution | Terminé et qualifié sous Linux | Construction propre reproductible, installation hors ligne, dix projets vierges, trois parcours métier en affichage EPSG:4326, accueil et cycle de vie temporaire. Recette Windows ouverte. |

Les projets d’exercice en EPSG:2154, 3946 et 3950 ont chacun terminé dans un profil du ZIP livré. Les sommets de contrôle ont été établis en amont avec GDAL/OSR. Le test vérifie les coordonnées enregistrées, la superficie, les fractions et longueurs, et la stabilité de l’empreinte après changement du SCR d’affichage. Les trois parcours produisent chacun une fiche et un registre cartographiques dans leur dossier déplacé. [Recette multi-SCR en Desktop](../plugin/tests/test_storage_crs_desktop.py)

Les branches de référence restent disponibles, dont `feat/gemapi-project-management` à `e159396` et `experiment/schema-physique` à `e59c24f`. La reconstruction et les recettes ont eu lieu sur des destinations distinctes. La révision de livraison reste sur la branche locale `feat/gemapi-schema-08b`, en attente de l’examen du gestionnaire.

Le commit `5f3dfad` consigne les recettes finales et `93a3a12` versionne les produits 0.9.0. Après le nettoyage final, `dist/` contient les douze fichiers de la livraison qualifiée, identiques à ceux de l’archive autonome Montagny 0.9.0. La distribution INIT-06, avec le ZIP 0.8.16 et la base modèle 800, reste accessible au commit `d66cabe` et sur la branche `feat/gemapi-project-management`.
