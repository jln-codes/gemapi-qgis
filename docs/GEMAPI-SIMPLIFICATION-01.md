# GEMAPI-SIMPLIFICATION-01 — modèle 901 et extension 0.9.1

> Rapport de la livraison initiale 0.9.1. Le modèle 901 est conservé par le [correctif 0.9.2 et nouvelle identité](GEMAPI-IDENTITY-01.md). Les empreintes ci-dessous concernent la livraison historique.

Édition complète, branche feat/gemapi-schema-08b. État de départ relevé : c0590c260bb08aab5b7e63682d6aa92590043310, branche déjà alignée sur sa référence distante. Sept fichiers de dist étaient absents (LICENSE, NOTICE et les cinq JPEG) ; ils sont reconstruits depuis leurs sources suivies. Aucun nouveau worktree permanent. Aucune intervention sur gemapi-app externe, les bases professionnelles, development ou main. INIT-07 reste différé.

## Arbitrages appliqués

Le [schéma canonique](../model/schema.sql) installe 48 tables, contre 49. La table digues_reperes, ses contraintes, index et déclencheurs sont supprimés. Les sections AH n’ont plus de fractions, de signature ou de FK vers le cours d’eau. Leur colonne geom_reference désigne désormais leur propre ligne ; ce nom technique est conservé pour limiter les ruptures. L’ancienne revision_validation devient version, révision générale transactionnelle. Les métadonnées de validation initiale restent conservées.

Les digues portent leur ligne orientée obligatoire. Les tronçons virtuels restent des intervalles métriques sur cette ligne et leurs géométries restent calculées. La correction d’une digue avec un découpage existant conserve les contrôles transactionnels de cohérence du découpage. Les parties physiques n’ont plus de geometry_reperage ni d’axe de substitution.

Les FK facultatives cours_eau_id des digues et AH désignent leur cours d’eau principal. Elles n’imposent aucune proximité, intersection, orientation ou correspondance. Modifier le cours d’eau ne modifie aucun tracé patrimonial. Les recherches spatiales proposent les objets à partir de leur propre géométrie ; elles n’infèrent pas de rattachement. Les regroupements des rapports suivent exclusivement les liens explicites.

CAL — Cale passe des cheminements aux ouvrages particuliers. Les référentiels installés contiennent 9 types de cheminements, 14 types d’ouvrages particuliers et 23 types d’ouvrages hydrauliques. Les autres nomenclatures sont conservées.

L’[inventaire détaillé](catalogue-901.md) provient de la comparaison des catalogues installés. Il inclut les colonnes, contraintes nommées, déclencheurs, vues, index ordinaires et tables RTree supprimés. Le [dictionnaire](../model/dictionnaire.md) et les [diagrammes](../model/README.md) sont régénérés depuis la base 901 construite.

## Matrice géométrique effectivement contrôlée

Chaque colonne ci-dessous est obligatoire, valide, non vide, XY et dans le SCR de stockage. Les CHECK utilisent des comparaisons explicites qui refusent aussi les résultats NULL des fonctions spatiales. Les contrôles portent sur INSERT et UPDATE. La digue exige en plus une longueur positive.

| Famille | Types autorisés |
| --- | --- |
| digues | LineString |
| ah_sections | LineString |
| ah_ouvrage | LineString |
| ah_stockage | Polygon |
| sites_terrestres | MultiPolygon |
| parties_physiques | LineString, MultiLineString, Polygon, MultiPolygon |
| structures_constitutives | LineString, MultiLineString, Polygon, MultiPolygon |
| ouvrages_hydrauliques | Point, MultiPoint, LineString, MultiLineString, Polygon, MultiPolygon |
| ouvrages_particuliers | Point, MultiPoint, LineString, MultiLineString, Polygon, MultiPolygon |
| equipements_mesure | Point, MultiPoint |
| cheminements | LineString, MultiLineString |
| vegetation | Point, MultiPoint, LineString, MultiLineString, Polygon, MultiPolygon |
| desordres | Point, MultiPoint, LineString, MultiLineString, Polygon, MultiPolygon |
| prestations | Point, MultiPoint, LineString, MultiLineString, Polygon, MultiPolygon |

Les contrats des cours d’eau, communes, contour administratif et bassin versant sont conservés. Les familles non spatiales restent sans géométrie. La restriction des prestations de site aux seules géométries multiples et la restriction particulière des risbermes/francs-bords sont retirées. Les prestations conservent leur géométrie effectivement utilisée, leur provenance, leur date de capture et leurs mesures historiques.

## Reconstruction de Montagny

Le témoin est la démonstration 900 distribuée au commit c0590c2. Les exports source conservent les UUID, dates, auteurs, révisions et liens. Les géométries conservées sont exportées en WKB exact, sans arrondi décimal. Les cinq sections AH et leurs géométries validées sont identiques au témoin. Les cinq digues et cinq AH reprennent leur cours d’eau connu à partir des anciens liens non ambigus, sans recherche par intersection.

Les [décisions par UUID et coordonnées](../demo/data/reconstruction-901.json) détaillent chaque reconstruction : sept cheminements suivent les médianes de leurs corridors, en conservant les coudes ; l’accès de crête reprend la portion de la ligne propre de sa digue située dans son ancien corridor ; l’escalier est une ligne fictive de huit mètres centrée sur son ancien point, transversale à la tangente locale de la digue. Les désignations, parents et suivis sont conservés.

Le désordre 81ad283b-11cd-5436-9668-bfcda8a84de5, « Affaissement de crête réparé », reçoit un point intérieur à sa partie physique 1024598f-8f4c-5e57-8a28-22c942f6cc5a. Le désordre c3dcff2d-fd33-5cac-9f92-07656d9e9b7e, « Érosion en berge », reçoit un point intérieur à sa partie physique f41c613e-9039-5ab7-85a9-6e3d6d5042d9. Ces positions qualifient exclusivement le scénario fictif ; elles ne constituent pas une méthode de localisation de données professionnelles. Les 98 autres géométries de désordres sont conservées octet pour octet.

Les 100 prestations restent identiques sur leurs attributs communs, leurs géométries, mesures, dates de capture, origines et révisions. Une prestation historique surfacique reste surfacique lorsque son cheminement parent devient linéaire. Les 161 observations, cinq lignes photos de visite, cinq JPEG originaux, 85 références photographiques valides et vingt références intentionnellement introuvables sont conservés. Les anciens fichiers d’illustration ne sont pas réintroduits.

La restauration est explicite dans une base neuve : le constructeur installe les tables et contraintes, restaure les données historiques, puis installe les déclencheurs métier. Il vérifie les mesures restaurées. Les contraintes géométriques et FK restent actives pendant la restauration. Les écritures ordinaires passent toujours par les déclencheurs, le contexte d’auteur et les transactions. Ce processus ne migre pas une base personnelle.

## Projet QGIS et formulaires

| Indicateur | 900 | 901 |
| --- | ---: | ---: |
| Couches totales, fond OSM compris | 80 | 67 |
| Couches SpatiaLite | 79 | 66 |
| Relations QGIS | 179 | 168 |
| Tables du modèle | 49 | 48 |

Sont retirées les six couches de dimensions interdites, la couche de repères hydrographiques, celle des axes physiques et cinq catalogues doublonnant les couches cartographiques : digues, sections AH, cheminements, équipements de mesure et tronçons virtuels. Leurs relations, formulaires, widgets et actions utiles sont reportés sur les représentations conservées. Les couleurs et styles sont maintenus.

Les géométries simples et multiples de même dimension partagent une couche. L’emploi direct des tables physiques a été examiné. Les vues typées sont conservées pour garantir une couche valide même sans première ligne, un FID fournisseur stable, les alias attendus et les actions métier qui contrôlent les écritures. Elles ne contournent pas les contraintes du modèle. Les catalogues encore présents servent à la navigation et aux sélecteurs de parents ; ils ne sont pas conservés pour atteindre un effectif historique.

Les formulaires de digue et section capturent une ligne propre obligatoire. Les sept familles d’objets liés ne proposent que les dimensions autorisées. Le formulaire de désordre permet une capture simple ou multiple et refuse une sauvegarde sans géométrie. Les actions travaillent par UUID et contrôlent les révisions. Les sélecteurs du jeu de démonstration chargent 168 objets sans erreur.

Le collecteur de démonstrations démarre depuis son registre temporaire stable. Sous Windows, il ne conserve ainsi pas le dossier du projet comme répertoire courant verrouillé pendant son nettoyage.

## Temps d’ouverture

Même poste Windows, QGIS 3.44.13, même processus et même profil, sept lectures alternées par version. Les couches sont chargées sans rendu réseau du fond OSM. Aucun export concurrent. Les six mesures après la première paire comparent les caches amorcés.

| Mesure | 900 | 901 |
| --- | ---: | ---: |
| Première lecture de la série | 2,023 s | 8,257 s |
| Médiane des six lectures suivantes | 1,876 s | 1,559 s |
| Étendue après amorçage | 1,798–1,969 s | 1,495–1,621 s |

La médiane diminue de 16,9 %. La première lecture 901 est plus lente ; les caches disque n’ont pas été purgés et cette première paire ne constitue pas un benchmark à froid. Ces mesures concernent le chargement du projet, pas le rendu réseau ni le délai jusqu’à l’affichage interactif complet.

## Calculs multiparties

Un UUID représente une fiche, indépendamment du nombre de parties géométriques. Les bilans distinguent fiches, parties, points, longueurs, surfaces et quantités déclarées par unité. Les totaux globaux sont établis avant les intersections. Les doublons d’un même UUID sont éliminés ; deux prestations distinctes au même lieu restent deux interventions. Les quantités sont additionnées une seule fois par prestation, en décimal exact, sans ventilation automatique entre tronçons virtuels.

Les intersections sont réunies par fiche avec ST_UnaryUnion. Les bornes communes des intervalles sont attribuées au tronçon commençant à la borne ; la fin d’un intervalle isolé reste incluse. Le total de la digue est indépendant de son redécoupage.

Le test de référence comprend une multiligne dont deux parties se recouvrent, une seconde intervention distincte au même lieu et un multipoint aux bornes 5 et 10 m. Le bilan conserve trois fiches, cinq parties, deux points et une quantité globale de 20 u. La longueur historique stockée est de 24 m ; les intersections réunies valent 20 m en comptant les deux interventions distinctes. Les découpages [0,5]/[5,10] et [0,3]/[3,7]/[7,10] donnent le même total global et les mêmes deux points. Une prestation copiée sur un parent MultiPolygon conserve ses 200 m² et sa capture après transformation du parent en MultiLineString. Les mêmes UUID répétés dans les résultats ne doublent pas les totaux.

## Qualification reproductible

Environnement réellement exécuté : Windows, cmd.exe, QGIS 3.44.13-Solothurn, Python 3.12.13, SQLite 3.53.4, SpatiaLite 5.1.0. Les essais graphiques automatisés utilisent Qt offscreen. Les PDF sont contrôlés par extraction de texte avec pypdf puis rasterisation Ghostscript et examen visuel.

- [Matrice et dix SCR](../tests/model/test_simplification_901.py) : installation EPSG:2154 et 3942 à 3950, types permis/interdits, NULL, vide, invalide, collection, Z, mauvais SCR, INSERT/UPDATE, FK facultatives, connexions indépendantes, révisions et intégrité.
- [Projets vierges](../plugin/tests/qualifier_projets_901.py) : dix projets valides ; premiers objets en 2154, 3946 et 3950 avec affichage 4326 ; déplacement dans un dossier avec espaces.
- [Comparaison historique](../tests/model/test_montagny_901.py) : tous les champs communs conservés, exceptions explicites de reconstruction, 98 désordres inchangés et révisions des cinq sections reprises.
- [Multiparties](../plugin/tests/test_simplification_reports_901.py) : recouvrements, bornes communes, traversées, parent multipartie, conservation des captures, absence de doubles comptes et invariance au redécoupage.
- Socle de 96 tests ciblés, complété par 14 contrôles de capture, session, connexion et libellés, soit 110 tests dans le lanceur principal : contrats des objets liés, transactions, prestations, assistant, interprétation linguistique, rapports, regroupements hydrographiques, photos et proximité.
- Outils conservés : capture, prévisualisation, accrochage et tracé avec changement de SCR ; sélecteur de types et d’UUID. Les tests de voix utilisent des réponses simulées et vérifient l’annulation, les erreurs, les sessions répétées et le maintien du brouillon.
- [ZIP extrait](../plugin/tests/qualifier_distribution_901.py) : profil vierge, ressource intégrée vérifiée, deux démos indépendantes et collecte après fermeture, constructeur CC50, rejet des versions 800/900 sans écriture.
- [PDF](../plugin/tests/qualifier_rapports_901.py) : 24 fiches avec les vingt mentions « Photographie indisponible », synthèse de trois pages, registre de 161 visites sur dix pages et bilan des cinq digues.

Les [PDF de qualification](qualification-901/) accompagnent cette livraison. Les sorties temporaires, clones de reconstruction et journaux restent dans audits/ et ne sont pas ajoutés comme archives de recette au suivi Git.

La commande de recette complète est : python plugin/tests/qualifier_901.py dist audits/recette-901 --temoin-900 audits/temoin-900.sqlite, exécutée avec le Python de QGIS. Le témoin se récupère par git show c0590c2:dist/montagny.sqlite. Omettre --temoin-900 pour les contrôles sans comparaison historique.

## Reproductibilité et produits

Deux constructions indépendantes du commit 127470d, dont une depuis un clone propre sans fichiers locaux, produisent exactement les mêmes douze fichiers. Les fins de ligne des ressources embarquées et notices sont fixées pour les clones Windows et Linux. La comparaison exécutée utilise le même environnement Windows/QGIS ; elle ne prouve pas l’identité binaire avec une autre version de SQLite ou de compression.

- ZIP installable : [gemapi-app-0.9.1.zip](https://github.com/jln-codes/gemapi-qgis/blob/e613acd/dist/gemapi-app-0.9.1.zip), 4 224 958 octets, SHA-256 72bfa5c0937359e375d16b94b6fb279b3fe212b752c6bfcecd94459f5721319d.
- Base autonome : SHA-256 38dfc28030dab2d40b125271ac21fa592b8e34d2e754554764a54c60be8ff0c9.
- Projet : SHA-256 f141048c8154c7cac9d9a0b4231501c0bccb8ebec77021c9390ce9f1d97ffff8.

Le dossier dist/ contient uniquement les produits 0.9.1 : ZIP, base, projet, cinq JPEG et quatre notices. Les PDF sont fournis séparément dans docs/qualification-901/. Le test complet du paquet vérifie également classFactory, l’activation, l’accueil adaptatif, l’ouverture de la démo, l’assistant et le déchargement du plugin extrait.

## Compatibilité et limites

Les bases 800 et 900 restent avec leurs extensions 0.8.16 et 0.9.0. Aucune migration silencieuse. Les sources et distributions historiques restent accessibles dans Git. La nouvelle distribution remplace exclusivement les produits présents dans dist/.

La recette interactive sur poste Windows réel reste à effectuer, notamment les enchaînements de formulaires natifs et les périphériques audio. La qualification Linux de cette version n’a pas été exécutée dans cet environnement Windows ; les résultats Linux 3.44.15 historiques concernent le modèle 900. Le banc de tests audio Windows reste instable : les 37 assertions de voix ont réussi dans un processus isolé, mais une répétition depuis le clone propre a été interrompue nativement pendant ce module. Les quatre scénarios de stabilité ont également réussi séparément. Cette observation ne permet pas de déclarer l’audio qualifié sous Windows. Le lanceur principal exécute les 110 tests métier et de cycle de vie indépendants ; --include-voice ajoute les 41 tests audio, dont tout échec reste bloquant pour cette exécution. Le code fonctionnel de voix est conservé.

Les tests de l’assistant vérifient les échanges simulés, sans requête payante ni transmission de données à un service externe. Les anciens scripts explicitement dédiés aux modèles précédents restent historiques et ne constituent pas la recette 901.
