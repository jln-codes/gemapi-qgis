# GEMAPI-RAPPORTS-01A — Recette Windows 0.9.9

Le dialogue propose **Fiches de prestations** et **Rapport synthétique**. Les sept sélecteurs secondaires sont remplacés par les unités structurantes et les tronçons virtuels. Le modèle 904, Montagny, ses cinq JPEG et le QGZ 0.9.8 restent identiques octet pour octet. [ZIP de recette](https://github.com/jln-codes/gemapi-qgis/blob/f759a38ee81f0692f6ff4975d3c2338ea1986656/dist/gemapi-qgis-0.9.9.zip) · [Intégrité et empreintes](recette-rapports-01a/integrite.json).

## Sélection, regroupement et véritable rattachement

Les unités proposées sont : cours d’eau, systèmes d’endiguement, digues, tronçons virtuels, aménagements hydrauliques, ouvrages constitutifs AH, sections AH, stockages AH et sites terrestres. Les fiches conservent le véritable support métier, y compris les sept familles secondaires. Les possibilités de rattachement lors de la saisie des prestations restent celles du modèle.

Les périmètres SE, Digue, AH, composantes AH et Site incluent leurs prestations directes et celles de leur patrimoine secondaire. Les ancêtres sont lus dans `v_liens_patrimoine` ; les désignations viennent de `v_objets_patrimoine`. Les métadonnées distinguent le parent immédiat des ancêtres. Le cours d’eau filtre uniquement ses prestations directement rattachées. Sa référence descriptive sur une digue ou un AH ne devient pas une filiation.

L’ancien mécanisme hydrographique regroupait aussi des prestations de digue, composante AH ou objet secondaire par le cours d’eau descriptif de leur support. Il reste dans le code historique de gestion des prestations ; les rapports utilisent désormais le contrat explicite de RAPPORTS-01A. Les expressions historiques de reconnaissance AH n’ajoutent plus d’appartenance aux rapports. Une mention AH éventuelle indique une filiation patrimoniale, sans évoquer une intersection géographique.

**Combinaison conservée :** plusieurs valeurs d’un même critère se cumulent par OU ; les critères distincts se combinent par ET. Sélectionner un SE et sa digue retrouve leur intersection, donc les prestations de cette digue une seule fois. Une sélection d’AH et de sa composante fonctionne de même. Plusieurs tronçons se cumulent par OU avec déduplication UUID. Deux familles de composantes AH différentes en présélection restent en intersection, comme auparavant ; ce choix peut produire zéro résultat. Les filtres d’année, commune, type, prestataire, technicien, statut et achèvement gardent leurs règles historiques. L’année ne répartit pas les mesures entre exercices ; la commune utilise l’intersection avec la géométrie historique.

Les regroupements gardent trois niveaux et tous les axes métier existants. Plusieurs niveaux patrimoniaux sont admis dans l’ordre SE → Digue → Tronçon, ou AH → une famille de composantes AH, avec des axes métier intercalables. Deux familles de composantes parallèles, un ordre inverse ou une combinaison SE/AH sont refusés. Les UUID restent des clés internes : deux homonymes ne sont pas fusionnés dans les groupes.

Un rapport sans filtre patrimonial comprend les prestations d’objets autonomes. Dans un regroupement sans unité correspondante, elles apparaissent sous **Sans unité structurante de ce type**. Une prestation de digue hors de tout tronçon apparaît sous **Aucun tronçon rencontré** lorsqu’elle est incluse dans un rapport non restreint aux tronçons. Aucun faux parent n’est créé. Un filtre spécifique « Patrimoines autonomes » n’est pas livré ; son opportunité reste à soumettre à l’utilisateur.

## Tronçons virtuels et mesures

Les tronçons proposés portent le nom de la digue et les bornes métriques. La liste est limitée par les SE et digues choisis, avec intersection de ces critères. Un tronçon déjà coché est conservé explicitement lorsqu’il sort du périmètre proposé : il peut conduire à zéro résultat et reste décochable. La sélection multiple est disponible.

L’appartenance directe ou indirecte à la digue est prouvée avant tout calcul géométrique. La géométrie historique de la prestation est intersectée avec le tracé du tronçon. Une prestation d’une autre digue est exclue malgré une intersection. La convention C6 est conservée : la borne droite d’un tronçon est exclue des contacts ponctuels lorsqu’un tronçon contigu commence à cette borne ; une extrémité terminale, y compris avant une lacune, reste incluse. Une intersection linéaire de longueur positive attribue la prestation aux tronçons concernés. Une surface traversée produit une longueur sur le tracé, sans ventilation de son aire. Les contacts ponctuels purs suivent la convention de bornes.

Le détail compte chaque UUID une seule fois. La synthèse peut présenter une prestation dans plusieurs groupes. Le total général utilise les UUID distincts ; les sous-totaux ne s’additionnent pas. Les lignes distinguent les mesures historiques de la prestation entière des longueurs et contacts d’intersection, nommés par tronçon. La quantité déclarée reste entière dans chaque occurrence et n’est jamais répartie. L’avertissement de recouvrement figure en tête des synthèses par tronçons. Les cellules longues peuvent se poursuivre sur une page suivante, selon le moteur existant.

## Composants conservés et réutilisés

- `report_scope.py` définit les neuf unités, les chaînes compatibles, le parcours ascendant corrélé sur le contrat 904 et les contacts géométriques. Chaque parcours vise les ancêtres d’une prestation ; aucune fermeture globale matérialisée ou nouvelle vue n’est créée. Le code SQL réutilise le contrat commun décrit dans `patrimoine.py` et dans le rapport du modèle 904.
- `report_data.py` conserve les règles métier des autres filtres, la préparation des lignes, la déduplication et les mesures historiques. Il fournit séparément les ancêtres et les contacts des tronçons. Les données de contacts ne sont calculées pour le transport PDF que lorsqu’un regroupement par tronçon les utilise.
- `report_dialog.py` conserve le comptage, les sélections multiples, les cartes, l’export hors ligne, l’annulation du choix de fichier et le processus isolé de génération. Les deux rapports analytiques sont retirés de ce dialogue.
- `report_analytics.py` et ses tests restent conservés : registre provisoire des observations, bilans et sommes décimales par unité, calculs C6 d’intersection. Ces fonctions et leur branche de rendu interne dans `report_worker.py` n’ont plus d’entrée dans le sélecteur utilisateur. Elles ne constituent pas une nouvelle offre de surveillance. Le nouveau calcul de contacts reprend la convention C6, avec preuve de filiation 904, et les deux parcours sont testés.
- Le moteur de fiche détaillée, les emprises capturées, les commentaires photographiques, les transactions de saisie et les outils spécialisés ne sont pas refondus. La synthèse reçoit les nouvelles appartenances et affiche les contacts en conservant sa présentation.

## Qualifications exécutées

Windows 11, QGIS Desktop **3.44.13**, Python **3.12.13**, SQLite **3.53.4**, SpatiaLite **5.1.0**. Commandes exécutées exclusivement avec cmd.exe. Les données sont Montagny fictif et des bases synthétiques sous audits ; aucun corpus institutionnel n’est utilisé.

**27 tests ciblés réussis.** Le contrôle indépendant reconstruit les parents à partir des FK physiques, en excluant la FK technique `controle_rattachement` et les références descriptives aux cours d’eau. Il compare les UUID et effectifs pour chaque objet de chacune des huit familles structurantes hors tronçons. Il vérifie également les sélections simultanées parent/descendant et les objets autonomes sur copie. Les cas synthétiques exercent point intérieur, borne commune, point terminal, ligne, surface, multipoint, absence d’intersection, autre digue et lacunes. La ligne historique de 300 m garde sa quantité déclarée de 320 m, avec des intersections de 50 et 250 m. Le scénario géométrique nouveau utilise EPSG:3946 ; Montagny utilise EPSG:2154. Le modèle et les mécanismes des dix SCR sont inchangés ; ce chantier ne revendique pas un nouveau rejeu exhaustif des dix SCR. [Tests](recette-rapports-01a/tests.txt).

Un scénario autonome est créé uniquement sur une copie de Montagny : un ouvrage particulier est détaché de son unité, sa prestation reste dans le résultat non filtré et dans le groupe explicite sans unité. Montagny canonique n’a pas été modifié.

Le banc QGIS Desktop installe le ZIP dans un profil vierge, ouvre une démonstration déplacée, retrouve 100 prestations non filtrées, vérifie les deux types et les neuf familles structurantes, configure SE → Digue → Tronçon et déclenche un véritable export hors ligne par le processus PDF. Le fichier final est écrit et le programme se ferme par l’action normale QGIS avec code 0. Zéro demande Python observée avec la politique habituelle. [Résultat graphique](recette-rapports-01a/desktop.json) · [Présélection](recette-rapports-01a/preselection.png) · [Tronçons et regroupements](recette-rapports-01a/troncons-regroupements.png).

Les tests d’export conservés et les contrôles des fiches patrimoniales passent. Le QGZ, le gabarit et les formulaires 0.9.8 ne nécessitent aucune modification. Les empreintes de Montagny et des cinq JPEG concordent avec `4c5070d`. Les vingt chemins photographiques intentionnellement absents restent absents ; plusieurs fiches de recette ci-dessous montrent leur cellule d’indisponibilité.

## PDF réellement produits et inspection visuelle

Les exemples sont rendus hors ligne, avec leurs emprises historiques et les photos disponibles :

- [Fiches d’un SE](recette-rapports-01a/fiches-se.pdf) : quatre UUID, quatre pages ; rattachements directs et secondaires conservés.
- [Fiches après présélection d’un tronçon](recette-rapports-01a/fiches-troncon.pdf) : un UUID, une page.
- [Synthèse par digue](recette-rapports-01a/synthese-digues.pdf) : quatre prestations distinctes, deux pages.
- [Synthèse SE → Digue → Tronçon](recette-rapports-01a/synthese-troncons_virtuels.pdf) : un UUID, deux pages avec avertissement et continuation de cellule.
- [Fiches de plusieurs tronçons](recette-rapports-01a/fiches-plusieurs-troncons.pdf) : six prestations, six fiches.
- [Synthèse de plusieurs tronçons](recette-rapports-01a/synthese-plusieurs-troncons.pdf) : six UUID distincts, neuf contributions aux groupes (4 + 3 + 2), six pages ; quantité déclarée 320 m conservée sur chaque prestation.

Toutes les pages de ces exemples ont été rendues avec **Ghostscript 10.06.0** et examinées en images : en-têtes, pagination, groupes, mesures, géométries, photos et cellules absentes. Aucune superposition ou perte de texte observée. La pagination du moteur peut laisser une page de continuation peu dense ; elle n’a pas fait l’objet d’une refonte esthétique. [Contrôle de la synthèse multiple](recette-rapports-01a/synthese-plusieurs-troncons-controle.jpg).

Les quatre exemples principaux ne produisent aucun avertissement avec l’extracteur pdftotext installé. Le PDF de FORMULAIRES-03 ayant produit **169 avertissements « No current point in closepath »** a également été rendu : les trois premières pages, comprenant les fonds cartographiques, restent visuellement lisibles. [Pages examinées](recette-rapports-01a/reserve-169-controle.jpg). Ce résultat n’établit pas l’origine exacte de tous les avertissements ni l’absence de défaut sur les dix-sept autres pages. Il justifie de conserver la réserve documentée sans refondre le moteur PDF en l’absence de défaut visuel démontré sur l’échantillon.

## Performances

Quatre passages sur Montagny, premier à froid puis médiane des trois suivants ; machine partagée. Les sélecteurs mesurés sont ceux réellement proposés aux rapports. Les temps de présélection incluent préparation des lignes et géométries ; les temps de regroupement mesurent Python, sans rendu cartographique.

| Mesure Montagny | Premier passage (ms) | Médiane des trois suivants (ms) |
|---|---:|---:|
| selecteurs | 21.07 | 1.80 |
| sans_filtre | 205.72 | 156.10 |
| effectif_se | 3.58 | 3.60 |
| preselection_se | 43.61 | 28.53 |
| effectif_troncon | 5.81 | 5.10 |
| preselection_troncon | 48.94 | 37.62 |
| groupes_digues | 0.07 | 0.02 |
| groupes_troncons_virtuels | 0.04 | 0.02 |

La copie synthétique ajoute 500 prestations aux cas géométriques. La sélection des tronçons retrouve 506 UUID et son comptage médian prend **54,26 ms**. Les données ne sont écrites que dans cette copie. Ces mesures ne constituent pas une garantie de temps maximal sur une base institutionnelle. [Mesures Montagny](recette-rapports-01a/mesures.json) · [Scénario multiple et charge](recette-rapports-01a/plusieurs-troncons.json).

## Reproduction et distribution

Les contrôles ciblés se rejouent avec l’environnement Python de QGIS : `python -m unittest test_report_scope_904 test_report_data test_report_patrimony_groups test_report_sectors_900 test_report_dialog_export test_report_worker test_feature_details`, avec plugin/ et plugin/tests dans PYTHONPATH. Pour les exemples synthétiques multiples, le test accepte GEMAPI_REPORT_SAMPLE pointant vers un nouveau fichier sous audits ; il y conserve sa base avant les lacunes. `plugin/tests/qualifier_rapports_01a_volume.py BASE_FICTIVE SORTIE` génère les deux PDF puis ajoute la charge de 500 prestations dans cette copie. Ne pas lui fournir une base de travail. Le banc PDF est `plugin/tests/qualifier_rapports_01a.py SORTIE_NEUVE`. Le banc graphique est `plugin/tests/qualifier_rapports_01a_desktop.py ZIP SORTIE_NEUVE --qgis EXECUTABLE_QGIS` ; il réutilise le lanceur FORMULAIRES-02 et la politique Python habituelle.

Le ZIP 0.9.9 est construit par `plugin/tools/build_plugin.py --reference-demo dist`. Le manifeste et les sources sont strictement contrôlés ; deux constructions Windows donnent des ZIP identiques. La base et le QGZ embarqués reprennent exactement les références distribuées. La construction canonique Linux 0.9.9 reste à effectuer depuis un clone propre, puis extraction en profil vierge et qualification avec les mêmes bancs. Le présent ZIP est explicitement une **distribution de recette Windows**. Aucune nouvelle base Montagny ou aucun QGZ n’a été reconstruit artificiellement.

Départ : development `4c5070d`. Le travail est publié uniquement sur development ; main et legacy sont conservées. AGENTS.md est actualisé uniquement dans son paragraphe de contexte. Les sources QField et gemapi-app ne sont pas modifiées. La recette interactive humaine reste distincte des parcours automatisés décrits ici.

La feuille de route place ensuite SURVEILLANCE-01, RAPPORTS-01B, QFIELD-02, QFIELD-03 et IMPORT-01. RAPPORTS-01B commencera par la comparaison des fiches de désordres de gemapi-app et sirs-suite. Aucun de ces lots n’est commencé. [Feuille de route](feuille-de-route.md).
