# GEMAPI-PARCOURS-02C — Finalisation des parcours Desktop

## Résultat

La version 0.9.15 conserve strictement le modèle 906. Le patrimoine utilise les outils natifs enrichis ; les écritures régulières passent par Prestations et Surveillance. Les suppressions explicites et la correction des métadonnées photographiques complètent Surveillance avant la mise en lecture seule de ses couches Desktop. Aucun changement de schéma, de référentiel ou de données Montagny n’est nécessaire.

Le poste de travail est Windows. Les commandes hôtes utilisent exclusivement cmd.exe. Les essais Ubuntu décrits ici utilisent Docker et un affichage virtuel ; ils ne constituent pas une recette sur un poste Linux interactif. Les parcours graphiques sont automatisés et ne remplacent pas la recette humaine de 0.9.15.

## Architecture et composants

Chaque utilisateur possède sa base SQLite. Les contraintes, transactions atomiques, annulations, révisions, traçabilité, verrouillages SQLite et protections entre édition native et écriture spécialisée restent conservés. Une combinaison future de bases devra traiter explicitement les conflits ; aucun mécanisme de combinaison n’est développé ici. [Doctrine](architecture-ecosysteme.md).

| Composant | Évolution |
|---|---|
| `linked_dialog.py`, `linear_dialog.py` | Interfaces concurrentes supprimées après qualification native PARCOURS-02B, confirmée par les contrôles ci-dessous. |
| `digues.py`, `ah_sections.py` | Anciens points d’entrée de ces interfaces supprimés ; leurs contrôles communs rejoignent `native_edit.py`. |
| `plugin.py`, `home.ui` | Deux groupes métier et accès directs au signalement et à la visite. Auteur, projets, Assistant IA et Aide sont conservés. |
| `native_edit.py` | Gardes partagées refusant les services spécialisés pendant une session native incompatible, sans la terminer. |
| `reparent_dialog.py`, `secteurs.py` | Gardes réutilisées ; transfert atomique et édition combinée tracé–tronçons conservés. |
| `surveillance_data.py` | Correction photo avec révision et suppression transactionnelle explicite sans cascade ni suppression physique. |
| `surveillance.py` | Confirmation des suppressions, messages de descendants bloquants, correction photo et retrait de référence depuis la galerie. |
| `suivi.py` | Contrats de champs et délégation au module Surveillance ; ancien dialogue de photographie retiré. |
| `feature_details.py`, `photo_gallery.py` | InfoBanner partagé, marges Qt sobres et retrait des derniers raccourcis d’écriture des fiches de consultation. |
| `form_layout.py`, `patrimony_forms.py` | Politique Desktop consultative, informations hydrographiques natives, protection des projets déjà ouverts. |
| `demo/projet/montagny.qgs.in`, constructeur | Retrait des actions Modifier/Supprimer digue et section ; gabarit et ressources alimentent les projets neufs et la démonstration. |

`linked_objects.py` conserve les services de rattachement, de validation et de transfert. La filiation, les rapports et la capture ne sont pas réécrits. ReparentDialog et SectorDialog restent disponibles. Le transfert s’effectue depuis la fiche de l’objet ; aucun rattachement d’objet déjà associé n’est ajouté depuis le parent de destination.

Les catalogues patrimoniaux non spatiaux accèdent aux tables physiques et restent éditables. Ils ne permettent pas de contourner la géométrie obligatoire. Les prestations conservent leurs quatre représentations consultatives, galeries et mesures historiques. Les dix représentations opérationnelles (quatre prestations, quatre désordres, observations, photos) sont verrouillées au niveau des couches du projet Desktop, sans rendre leurs tables physiques non modifiables. Un rôle de projet explicitement différent de Desktop est respecté ; le prototype QField demeure inchangé.

## Surveillance et médias

La gestion propose « Modifier le désordre », « Corriger l’observation » et « Supprimer… ». Corriger conserve l’UUID ; ajouter une observation crée un événement distinct. Les galeries de l’observation enregistrée permettent de corriger les métadonnées d’une photographie ou de retirer sa référence. Le fichier, son chemin et son observation ne sont pas déplacés par une correction de métadonnées.

Une suppression exige confirmation, contrôle la révision et s’exécute dans une transaction. Un désordre ayant des observations ou une observation ayant des photographies ne sont pas supprimés. Le message indique les descendants à examiner. Aucune cascade n’est introduite. Le retrait d’une référence ne supprime jamais son fichier, même lorsqu’il a été importé par Surveillance. Le mécanisme existant de préparation, publication, compensation et récupération des imports interrompus reste inchangé ; une transaction SQL ne rend pas les copies de fichiers atomiques à elle seule.

Les fiches de désordre, observation et photographie affichent conjointement lecture seule, module à utiliser, contexte enregistré non cliquable et actualisation. L’historique, les galeries, les métadonnées et la traçabilité restent consultables. Aucun code Python de formulaire embarqué ni changement de politique globale de sécurité n’est introduit.

## Pool QGIS : diagnostic et réserve

Le défaut historique avec quatre connexions n’a pas été reproduit dans les parcours retenus. Les profils jetables conservent le réglage par défaut ; aucune préférence utilisateur n’est modifiée et seize connexions ne sont pas une condition de fonctionnement de cette livraison.

L’investigation compare d’abord le ZIP original 0.9.14, puis le candidat 0.9.15 : ouverture et lecture des couches, quatre fiches de prestations à trois hauteurs, listes natives filtrées, sélection, brouillon natif, formulaires enrichis, création depuis le parent et opérations de Surveillance. Les essais instrumentés distinguent le pool des fournisseurs QGIS des connexions métier `spatialite.connect`, ouvertes explicitement et fermées par leurs gestionnaires. Les itérateurs de diagnostic sont fermés après chaque lecture.

Deux tentatives initiales simultanées ont atteint un délai de surveillance au démarrage (dont un chargement NumPy sous verrou d’import). La pile obtenue ne démontre pas une attente du pool SpatiaLite. La reprise séquentielle après import et les véritables parcours Desktop ont terminé avec quatre connexions. Les expressions inter-couches et sélecteurs ont été examinés ; aucune cause n’étant démontrée, aucune réécriture spéculative n’est introduite. Le blocage intermittent antérieur reste une réserve, avec nécessité de recueillir une pile au moment d’une nouvelle reproduction. Une réussite ponctuelle ne prouve pas sa disparition.

## Qualification hydrographique

| Élément existant | Consommateurs et portée |
|---|---|
| `cours_eau.direction` | Attribut 0/1/NULL, traçabilité et invalidation après changement géométrique dans `model/schema.sql`. Présenté comme orientation confirmée dans la fiche. |
| `section` | Colonne générée stockée : `ST_NumGeometries(geom)`. Nombre de composantes, pas une section AH. |
| `valide` | Colonne générée : orientation vraie et une composante. Ce résultat ne garantit pas à lui seul l’admissibilité stricte d’un axe. |
| `_axes` | Vue technique supplémentaire : ligne simple, ouverte, non nulle et de longueur positive. Conservée sans modification. |
| `watercourse_labels.labels_query_sql(qualifications=True)` | Consommateur optionnel de `_axes`, qualifié par `test_watercourse_labels.py`. Aucun appel de production avec cette option n’a été trouvé. Les listes ordinaires ne requièrent pas cette qualification. |
| Digues et tronçons virtuels | Utilisent leurs tracés propres et intervalles ; aucune nouvelle dépendance à l’orientation du cours d’eau principal. |

Le fournisseur masque certaines colonnes générées : deux champs d’expression de présentation, `gemapi_cours_composantes` et `gemapi_cours_qualifie`, reproduisent leurs calculs à partir de la géométrie et de `direction`. Ils sont calculés, visibles et en lecture seule. La qualification vérifie leur égalité avec SQLite pour les 105 cours d’eau de Montagny et des cas synthétiques, ainsi que l’invalidation après changement géométrique. Une expérimentation d’indicateur supplémentaire utilisant une fonction d’expression indisponible a été abandonnée avant livraison. Aucune colonne physique n’est ajoutée.

La suppression éventuelle de notions hydrographiques historiques nécessite un arbitrage ultérieur. Cette livraison restaure leur lisibilité sans les imposer aux prestations ni modifier `_axes`.

## Qualifications réalisées

Environnement Windows : QGIS 3.44.13, Python 3.12.13, Qt 5.15.13, SQLite 3.53.4, SpatiaLite 5.1.0. Environnement de construction et d’essais conteneurisés : Ubuntu 24.04, QGIS 3.44.16, Python 3.12.3, Qt 5.15.13, SQLite 3.45.1, SpatiaLite 5.1.0. L’image officielle `qgis/qgis:ltr-noble` est figée par le digest `sha256:6d433106ecc274c1adf1269529377036b11e66b58083972f030e3f362edb284c`.

| Contrôle | Résultat et limites |
|---|---|
| Écritures natives | 32 cas simples/multiples sur les sept familles secondaires, digues et sections AH, sous Windows et dans le conteneur : création, attributs, géométrie, annulation, verrou SQLite, suppressions autorisées/refusées, relecture indépendante. |
| Création depuis parent | Neuf familles dans QGIS Desktop conteneurisé : parent prérempli, sélecteur, enregistrement explicite, brouillon antérieur conservé et annulation de capture. |
| Catalogues patrimoniaux | Cinq catalogues physiques : attributs modifiables, géométrie conservée, annulation, création sans géométrie refusée, contrôle SQL indépendant. |
| Surveillance | Création combinée avec deux photos, observations successives sur le même désordre, corrections, visite directe, métadonnées, retrait des références, refus avec descendants puis suppressions autorisées ; fichiers et originaux conservés. |
| Transactions de Surveillance | Tests des révisions périmées, erreurs, conservation des fichiers et intégrité référentielle ; services d’import existants conservés. |
| Brouillon pendant activation | Politique différée jusqu’à la fin explicite de la session native ; aucune validation ou annulation imposée. Désactivation/réactivation et rôle de collecte explicite contrôlés. |
| Prestations | Quatre vues × quatre onglets × trois hauteurs, soit 48 états : occupation de hauteur conservée, marges et bandeau commun, aucune écriture des lignes historiques. |
| Sécurité Python | Profils vierges avec politique Ask, aucune préautorisation globale ; zéro demande dans les parcours réussis. |
| Non-régression | Transfert atomique, lectures de fiches, portée des rapports, intersections des tronçons, génération de projets, écritures de prestations, capture, libellés hydrographiques, chemins photo, menu et paquet installable. |

Les deux anciens bancs `test_report_sectors_900.py` et `test_project_generation.py` utilisent désormais les désignations et produits du modèle courant, en conservant leurs objectifs. Les anciens scénarios visant explicitement LinkedDialog/LinearDialog ne constituent plus des parcours courants ; les bancs natifs les remplacent pour l’équivalence d’écriture. Aucune concurrence multi-utilisateur sophistiquée n’est un critère de réussite.

Les suites ciblées totalisent 73 tests réussis, en complément des parcours graphiques et des 32 cas natifs par environnement. Les six contrôles du rapport détaillé passent, notamment l’affichage « Photographie indisponible », les chemins relatifs et la pagination. Les avertissements de dépréciation Qt/GDAL restent visibles ; aucun moteur PDF n’est modifié pour les masquer.

Les temps d’ouverture de 18 fiches Windows sur le candidat, mesurés avec traitement des événements, deux attentes graphiques et redimensionnement inclus, vont de 405 à 1 735 ms. Ce sont des temps de parcours automatisé, pas des mesures SQL isolées. Les 548 objets de Montagny ne représentent pas toutes les bases réelles. Les résultats détaillés, empreintes et captures de livraison sont joints au présent rapport.

Le [résultat structuré](qualification/PARCOURS-02C/resultats.json) distingue les scénarios du candidat et ceux du ZIP final. Leurs fichiers exécutables, gabarits, QGZ et démonstration sont identiques ; seuls l’aide et le guide du constructeur ont été actualisés entre les deux archives. Les 48 états de prestations passent sous Windows et en conteneur. Le ZIP final est installé et exercé dans des profils vierges pour Surveillance sur les deux environnements, les listes natives Windows, les prestations et le transfert atomique en conteneur. La navigation native conserve les filtres, sélections et brouillons ; aucune action contextuelle Surveillance n’est enregistrée.

Le [PDF de non-régression](qualification/PARCOURS-02C/rapport-prestations.pdf) est un véritable export depuis le dialogue installé. Ses deux pages ont été rendues avec Poppler et examinées visuellement ; aucun défaut de texte coupé ou de superposition n’a été observé. Sa pagination de continuation et l’absence volontaire de fond cartographique sont conservées.

Captures réelles Windows : [menu](qualification/PARCOURS-02C/accueil.png), [signalement et première observation](qualification/PARCOURS-02C/signalement.png), [suppression refusée](qualification/PARCOURS-02C/suppression-refusee.png), [galerie et opérations](qualification/PARCOURS-02C/galerie-operations.png), [correction photo](qualification/PARCOURS-02C/metadonnees-photo.png), [visite directe](qualification/PARCOURS-02C/visite.png), [cours d’eau](qualification/PARCOURS-02C/cours-eau.png), [fiche photo consultative](qualification/PARCOURS-02C/photo-consultation.png), [historique et désordre](qualification/PARCOURS-02C/desordre-consultation.png), [galerie d’observation](qualification/PARCOURS-02C/observation-galerie.png), [catalogue](qualification/PARCOURS-02C/catalogue.png), [liste native filtrée](qualification/PARCOURS-02C/liste-native.png), [prestation à 600 px](qualification/PARCOURS-02C/prestations-600.png), [à 900 px](qualification/PARCOURS-02C/prestations-900.png) et [photographies](qualification/PARCOURS-02C/prestations-photos.png).

Pour reproduire les parcours, utiliser les scripts conservés dans `plugin/tests/` avec un dossier de sortie neuf sous `audits/` : `qualifier_surveillance_02c.py`, `qualifier_consultation_02c.py`, `qualifier_parcours_02a.py`, `qualifier_fiches_02b.py`, `qualifier_creation_native_02b.py`, `qualifier_recette_01.py` et `qualifier_rapports_01a_desktop.py`. Le lanceur commun accepte le ZIP, le dossier de sortie et `--qgis` suivi du chemin de QGIS Desktop. Ne pas fournir `--connexions` : le réglage final qualifié est quatre. Pour la comparaison historique, utiliser le ZIP original archivé, jamais une reconstruction de 0.9.14. Le scénario `qualifier_consultation_02c.py` exige les composants 0.9.15 ; employer le banc de fiches et celui de navigation pour la référence 0.9.14.

## Conservation, distribution et réserves

La base canonique 906 est conservée à l’identique, avec ses 548 objets, 429 liens, cinq JPEG et vingt références volontairement absentes. Aucune donnée des essais n’entre dans la distribution. Les archives originales 0.9.12 et 0.9.13 restent locales ; 0.9.14 est archivée sous `audits/PARCOURS-02/reference-0.9.14/`, SHA-256 `220b6306dd8183a3977a65077ec3d43bca601ab6fc75f68c1bd9c62a2d00d4e6`, référence fonctionnelle `eff56cf28a8f1962696093d1e17e2b588d6217c5`.

La construction finale se fait à partir des sources commitées dans un clone propre du conteneur Linux. Le poste hôte reste Windows ; aucune recette humaine ni installation sur un poste Linux physique n’est revendiquée. Le ZIP autonome contient une seule démonstration, son QGZ et ses ressources. Les empreintes et résultats finaux sont consignés dans les annexes de livraison.

Les sources fonctionnelles sont commitées en `0af3c06`, la notice en `53706e6`. Trois constructions donnent le même ZIP SHA-256 `ea83993cbaf87f388c68cd2584d3c57da577b926806b855c4adb4acf7cf1acd3`. Le validateur de distribution passe dans le conteneur et sous Windows : modèle 906, 31 colonnes géométriques, 26 index spatiaux, quatre vues spatiales et 65 couches locales. La base embarquée conserve exactement l’empreinte 0.9.14 : `8c71945c020ec8779ff89056b12c2a954eef7181ca1ee9c35c616134afa7164f`. Les cinq JPEG sont également identiques octet pour octet. [Empreintes](qualification/PARCOURS-02C/SHA256SUMS).

Un premier nettoyage du banc de catalogues Windows a rencontré un fichier retenu par le pool fournisseur après les contrôles d’écriture. Le banc ferme désormais QGIS avant de nettoyer son dossier jetable ; la reprise réussit sans ignorer les erreurs ni forcer la suppression. Ce comportement est distinct du blocage historique du pool à quatre connexions. Les données et profils temporaires restent hors Git dans `audits/`.

Le banc existant `test_demo_update.py` passe de l’archive originale 0.9.14 à 0.9.15 sous Windows et sur le système de fichiers interne du conteneur : trois rechargements, unicité des abonnements et minuteries, transmission des baux, intégrité des ressources, fournisseur gardé ouvert, récupération après interruption et suppression après fermeture normale. Un avertissement `ResourceWarning` concernant le collecteur asynchrone est observé, sans échec des assertions de conservation ou de suppression.

La première exécution de ce banc sur le dossier Windows monté dans le conteneur atteint son délai. Une sonde isolée démontre que `F_SETLEASE` y échoue avec `EINVAL` (22), alors que le même bail réussit sur le système Linux interne. Le collecteur refuse donc prudemment de supprimer les fichiers ; aucune protection n’est désactivée. Cette limite du montage de qualification n’est ni une régression démontrée du nettoyage Windows, ni une reproduction du blocage du pool QGIS. Les deux reprises sur leurs systèmes de fichiers natifs réussissent.

Réserves : recette humaine 0.9.15 à réaliser ; blocage historique du pool non reproduit et non déclaré corrigé ; validation interactive sur poste Linux indisponible ; audio matériel Windows toujours non qualifié. Les futurs médias unifiés, échanges QField, rapports de surveillance, import et outils environnementaux ne sont pas commencés.

Seule `development` est publiée. `main` reste à `29a9891f4779a50d802d99fc179a4f4bba49b4e9` et `legacy` à `103bd5ac6f77d0c7347f2a8dc349a2e4787ac9b2`.
