# Construire et qualifier le modèle 925

La qualification officielle utilise Linux et le Python de QGIS. La référence de qualification est QGIS 3.44.15 avec SQLite 3.45.1 et SpatiaLite 5.1.0. La [CI](../.github/workflows/qualification.yml) épingle la suite de paquets QGIS LTR et contrôle les versions installées. La construction locale Windows reste distincte de cette qualification.

Utiliser un clone propre de la révision à qualifier. Les deux éditions partagent le modèle 925, la version candidate unifiée 0.9.69 et le format terrain 16. Le constructeur GEMAPI-QGIS conserve les 51 tables. [La composition SEAH-Suivi](../plugin/tools/seah.py) installe le SQL spécialisé à 49 tables avec marqueurs de SCR. Elle sélectionne les modules, commandes, familles et styles dans un espace temporaire. Elle reconstruit les relations, les options de formulaire et les données de démonstration avant la fabrication des ZIP. Le contrôle final examine également les archives imbriquées.

Le ZIP GEMAPI installe `gemapi_qgis`. La composition SEAH-Suivi produit `seah_suivi_qgis` et applique la palette verte aux icônes PNG et SVG. Chaque extension intègre le sous-module `terrain` avec la préparation, le retour et la ressource QML des missions. Vérifier les [cinq ressources du modèle 925](../model/README.md#ressources-officielles-du-modèle-925) à la révision qualifiée. Construire le projet à neuf et préparer les missions au format 16. Les deux extensions partagent le registre QGIS des types de widgets patrimoniaux. Chaque widget est fourni par l’édition de la base chargée. Les logos personnalisés sont conservés dans les dossiers `gemapi` et `seah-suivi` du profil QGIS, transmis également aux processus PDF.


## Charte cartographique 925

La [charte commune](../plugin/gemapi_qgis/cartography.py) organise les familles dans les deux éditions et leurs missions. Les couches ponctuelles précèdent les lignes et les polygones d’une même famille. L’ordre de rendu suit la légende. Les polygones métier ont un remplissage uni à 50 % d’opacité et un contour opaque dans la même couleur familiale. La couche et le symbole restent opaques. Les tronçons portent des marques transversales et une étiquette reprenant uniquement leur désignation. La couche Tronçons lit la vue calculée en lecture seule avec le fournisseur virtuel de QGIS. Le filtrage cartographique porte ainsi sur les tronçons eux-mêmes, y compris lorsque plusieurs appartiennent à la même digue. La légende regroupe les géométries et fiches par famille de composants. Les équipements de mesure et les cheminements restent des couches simples. Les observations avec dessin propre utilisent un losange, une ligne ou un polygone indigo selon cette même règle. Les dessins des prestations se distinguent des emprises enregistrées. Les couches de territoire et le fond conservent leurs symboles et leur fournisseur.

Pour appliquer la charte à un QGZ Desktop 925 déjà créé, créer une copie dans le même dossier avec le constructeur. Le chemin relatif de la base et des photographies reste valide. La copie reprend les actions, formulaires, mises en page et pièces embarquées. Les couches métier de la copie suivent la charte et l’ordre de rendu suit les niveaux de la charte. Le QGZ source et la base SQLite sont conservés.

```bash
/usr/bin/python3 plugin/tools/projet_qgis.py --charte --source "Mon projet.qgz" "Mon projet – charte 925.qgz"
```

### Mises en page natives A3

Le constructeur et l’extension utilisent les mêmes gabarits PyQGIS. La construction en ligne de commande initialise un profil QGIS isolé, une police DejaVu Sans et un environnement numérique déterministe pour la sérialisation des mises en page. Lors de la construction d’un QGZ, le fournisseur QGIS consulte une copie SQLite temporaire afin de préserver les octets de la base réelle, notamment les statistiques spatiales que le fournisseur peut actualiser lors de sa lecture. Le gestionnaire des mises en page comporte les cartes territoriales SE, AH et SE + AH, les systèmes d’endiguement et aménagements hydrauliques disposant d’enfants géolocalisés, ainsi que les milieux naturels géolocalisés dans l’édition complète. Le cadrage repose sur les enveloppes des géométries structurantes dans le SCR de stockage. Le format A3 choisit son orientation selon les proportions et ménage au moins 10 mm sur chaque côté. Le fond et les périmètres de contexte sont atténués par des styles propres à la carte ; les couches et leurs styles généraux demeurent disponibles dans le projet. Les désordres utilisent les trois vues de géométrie effective, sans filtre supplémentaire d’urgence ou d’archivage. Une couche native privée de lecture des digues, référencée uniquement par les mises en page, permet de les représenter au-delà de la limite d’échelle de leur couche métier. Elle ne figure pas dans l’arborescence. Les prestations ne figurent ni dans les cartes ni dans leurs légendes.

Le filtre natif de légende par contenu de carte conserve uniquement les symboles utiles et s’actualise avec les couches. Les familles multidimensionnelles ont un titre de groupe unique et des entrées Points, Lignes ou Surfaces. Une légende QGIS standard aligne chaque symbole sur sa propre ligne ; les entrées de couches distinctes ne peuvent être fusionnées proprement sur une seule ligne dynamique. Le modèle garde cette présentation native. Les cartes couvrent le périmètre entier. Pour des restitutions de détail sur un patrimoine très étendu, l’atlas QGIS est une option de personnalisation à partir d’une couche de couverture choisie par l’utilisateur.

Après validation effective des écritures structurantes, l’extension compare les emprises et rattachements des cartes enregistrées. Les objets graphiques des mises en page existantes sont conservés lors du recalage, y compris les styles personnalisés ; un changement d’orientation replace les éléments obligatoires. Les mises en page automatiques devenues hors périmètre, notamment les anciennes cartes individuelles des digues et composants AH, sont retirées à l’ouverture du QGZ et lors de la restauration. Les copies renommées sont conservées. La commande de restauration agit seulement sur les cartes portant l’identité de l’édition et leur nom automatique enregistré ; une copie renommée reste personnelle même si elle hérite des propriétés de la carte. Le contrôle automatisé couvre les deux orientations, la persistance dans le QGZ et la restauration dans un profil QGIS vierge.

## Qualification coordonnée

Depuis la racine, exécuter les mêmes commandes que la CI.

```sh
/usr/bin/python3 scripts/check_public_content.py
/usr/bin/python3 tests/test_public_content.py
/usr/bin/python3 -m unittest tests.test_distribution_manifest tests.test_seah
/usr/bin/python3 scripts/qualifier_editions.py
```

Le répertoire imprimé sous `audits/` conserve les journaux, les copies de travail et les preuves. Les phases `reference`, `desktop`, `graphique`, `terrain` et `reinstallation` s’exécutent depuis l’arbre correspondant. Le banc de coexistence installe ensuite les deux extensions ensemble dans un profil vierge pour chacun des deux ordres d’installation et vérifie le passage d’un projet à l’autre, les échanges, les PDF, le redémarrage et la désinstallation indépendante. Une fois les deux lots qualifiés, le script déplace le précédent sous ce répertoire de travail puis installe les candidats dans `dist/gemapi/` et `dist/seah-suivi/`. Chaque dossier contient une extension, les notices, les licences, `QUALIFICATION.md` et le manifeste SHA-256 portant la révision Git. La phase `reference` génère les deux missions dans le sous-dossier `missions/` des preuves de chaque édition sous `audits/`. Les contrôles cartographiques, de contenu et les refus croisés utilisent ces archives internes sans les inclure dans les candidats, leurs manifestes ou l’artefact `gemapi-recette`. Contrôler chaque manifeste depuis son dossier avec `sha256sum -c manifeste-925.sha256`. Les deux arborescences de travail et de livraison sont ignorées intégralement.

Les couches OGR de collecte utilisent `NOLOCK=NO` afin que les lectures ouvertes avant la première écriture restent compatibles avec le passage de SQLite en mode WAL. En complément de la CI, ouvrir une mission dans QField, créer un composant, ouvrir puis rouvrir le formulaire Prestations et contrôler les listes et les associations mixtes. Vérifier les journaux SQLite, fermer puis rouvrir le projet avant le retour et le rejeu.

## Construction isolée

### Windows

Installer QGIS LTR avec son Python et Git for Windows, puis ouvrir une invite `cmd.exe` ordinaire à la racine d’un clone propre. Aucun Python système, droit administrateur ni changement permanent du PATH n’est nécessaire.

```cmd
build.cmd gemapi
build.cmd seah-suivi
```

Les sorties sont `dist/gemapi/gemapi-qgis-0.9.68.zip` et `dist/seah-suivi/seah-suivi-qgis-0.9.68.zip`, avec notices et manifeste portant la révision Git. Ces lots locaux ne sont pas officiellement qualifiés. Le lanceur refuse tout dossier de sortie existant, y compris un lot qualifié, avant de construire ou télécharger. Pour une autre tentative :

```cmd
build.cmd gemapi --output audits/essai-2/gemapi
build.cmd seah-suivi --output audits/essai-2/seah-suivi
```

QGIS est recherché dans le PATH, les installations `QGIS*` sous Program Files et les dossiers utilisateur, puis les emplacements usuels OSGeo4W ; le lanceur LTR est préféré dans chaque installation. Git est recherché dans le PATH, `%LOCALAPPDATA%\Programs\Git` et Program Files. Une dépendance absente produit une erreur explicite. Pour un emplacement particulier, définir `GEMAPI_QGIS_ROOT` dans cette console uniquement. Les variables de l’appelant sont restaurées au retour. Après l’initialisation QGIS, le lanceur Python réintroduit le dossier de Git dans le PATH des sous-processus. La composition SEAH garde les chemins PyQGIS du PYTHONPATH et retire ceux des sources parentes.

Les attributs Git imposent LF aux textes, dont les SVG, JSON de charte, manifestes photo et gabarits, CRLF aux lanceurs Windows, et laissent les binaires intacts. Un clone neuf avec `core.autocrlf=true` ne demande aucune restauration manuelle de ressource. Sur un ancien checkout, préférer un clone neuf ; ne pas réinitialiser de modifications personnelles.

### Démonstration canonique sous Windows

La reconstruction Windows à neuf diverge toujours de la référence Linux du modèle 925 : les versions de bibliothèques enregistrées dans SQLite et la sérialisation des mises en page QGIS diffèrent. Elle bloque donc le contrôle d’empreinte Montagny. Les empreintes attendues restent inchangées.

Par défaut sous Windows, le lanceur annonce et télécharge le ZIP public 0.9.68 de la même édition dans `audits/build-references/`, puis le transmet au constructeur avec `--reference-demo`. Seul `montagny.tar.xz` est repris ; son contenu décompressé doit correspondre à la taille et au SHA-256 figés de l’édition courante. Aucun code du ZIP public n’est réutilisé. Le cache est réutilisable hors ligne ; une référence corrompue ou de l’autre édition est refusée. Un clone neuf nécessite un accès réseau à GitHub lors du premier appel, ou une référence locale explicitement fournie :

```cmd
build.cmd gemapi --reference-demo C:\references\gemapi-qgis-0.9.68.zip
build.cmd seah-suivi --reference-demo C:\references\seah-suivi-qgis-0.9.68.zip
```

`--reference-demo` accepte aussi un dossier de démonstration complet vérifié. Pour diagnostiquer une reconstruction à neuf, utiliser `build.cmd gemapi --rebuild-demo --output audits/essai-neuf/gemapi` : le refus d’empreinte reste actif. La reproductibilité du ZIP local repose sur les mêmes sources, la même référence et la même pile de compression ; elle ne prétend pas rendre les moteurs QGIS/SQLite de systèmes différents identiques. La [réserve Windows initiale](GEMAPI-WINDOWS-01B.md#construction-et-réserves) reste un constat historique.

Qualification ciblée du 29 décembre 2026 : Windows 11, QGIS 3.44.13, Python QGIS 3.12.13, Git 2.52.0, SQLite 3.53.4 et SpatiaLite 5.1.0. Les deux commandes passent depuis un clone propre `core.autocrlf=true` avec un PATH initial réduit aux dossiers Windows, sans Git ni Python. Les deux ZIP obtenus sont identiques octet pour octet aux ZIP publics 0.9.68. Installation par le gestionnaire QGIS dans deux profils vierges, ouverture, formulaire natif, déplacement, fermeture/réouverture et conservation des QGZ : validés par parcours graphique automatisé. Respectivement 73 et 70 couches SpatiaLite valides ; chaque édition retrouve 123 photos et les 20 absences intentionnelles. Les refus de sortie existante (avec un témoin `QUALIFICATION.md`), de référence corrompue ou d’autre édition et de dépendances absentes sont contrôlés ; aucun fichier versionné modifié après construction.

Les 18 tests d’outillage comptent 17 succès et un saut explicite sous Windows : le système refuse la création d’un lien symbolique sans privilège (1314). Le contrôle négatif reste exécuté sous Linux. Les 13 tests de contenu public passent. Les contrôles de contenu restent actifs à chaque construction, ainsi que l’inspection récursive SEAH. Les preuves détaillées sont sous `audits/build-windows-01/`. Il s’agit d’une qualification d’outillage, sans nouvelle recette métier humaine. Réserve : le processus GEMAPI Desktop a terminé avec une violation d’accès à la fermeture après avoir produit ses résultats ; la fermeture SEAH est normale. Cette anomalie de fermeture reste suivie dans ROADMAP, sans modification métier dans ce lot.

### Linux

Avec QGIS et ses dépendances de construction installés (voir la CI), les commandes locales les plus courtes sont :

```sh
QT_QPA_PLATFORM=offscreen QGIS_PREFIX_PATH=/usr /usr/bin/python3 scripts/build_local.py gemapi
QT_QPA_PLATFORM=offscreen QGIS_PREFIX_PATH=/usr /usr/bin/python3 scripts/build_local.py seah-suivi
```

Elles reconstruisent Montagny à neuf et refusent les dossiers de sortie existants. `--output` et `--reference-demo` sont également disponibles. La chaîne de qualification officielle conserve ses commandes et reconstruit toujours les références à neuf.

Pour un essai local, choisir des chemins neufs. La construction seule ne remplace aucun lot courant.

```sh
export QT_QPA_PLATFORM=offscreen QGIS_PREFIX_PATH=/usr PYTHONDONTWRITEBYTECODE=1
/usr/bin/python3 plugin/tools/build_plugin.py --edition gemapi --distribution audits/essai/gemapi --revision "$(git rev-parse HEAD)"
/usr/bin/python3 plugin/tools/build_plugin.py --edition seah-suivi --sources audits/essai/sources --distribution audits/essai/seah-suivi --revision "$(git rev-parse HEAD)"
bash scripts/qualifier_distribution.sh audits/essai/gemapi audits/essai/gemapi-preuves reference
bash audits/essai/sources/scripts/qualifier_distribution.sh audits/essai/seah-suivi audits/essai/seah-preuves reference
```

Pour poursuivre, rappeler les mêmes scripts avec les autres phases dans l’ordre indiqué. L’option `--sources` conserve un arbre de qualification interne. Ne jamais le distribuer. Les seuls livrables sont les fichiers du manifeste et le manifeste lui-même.

Le ZIP Desktop embarque la démonstration autonome. La commande `--demo` reconstruit son dossier et `--extraire` l’extrait d’un ZIP dans un dossier neuf. Les missions complète et sélective sont préparées pour la qualification depuis cette même démo (`--missions-qualification ZIP_INSTALLABLE --sortie DOSSIER_NEUF` sous `audits/`). Leurs identités de collecte et certains instants métier diffèrent entre constructions. L’utilisateur peut créer ses propres missions depuis l’extension installée.

Les tests hors interface couvrent le modèle, les connexions protégées, les rapports et la réintégration de missions dans les dix SCR. Les bancs graphiques QGIS vérifient les projets dans un profil vierge, les formulaires et la réinstallation des ZIP dans une même session. Le contrôle cartographique produit une image du rendu et une capture de légende de la démo et des deux missions pour chaque édition. Le [rapport des référentiels](GEMAPI-REFERENTIELS-01.md) décrit les essais de la livraison d’origine. La [réserve SQLite 3.53.4](GEMAPI-SQLITE-INTEGRITE-01.md) continue de s’appliquer.

Le format terrain 16 regroupe les supports de mission dans un GeoPackage. Les vues de lecture assemblent par dimension les formes propres et héritées. Une prestation partielle conserve une représentation de départ lorsque ses contributions ne sont pas toutes disponibles. Le projet identifie les couches par rôle et identifiant QGIS. Les tables de fiches, de formes, de références et de commandes restent privées.

Le GeoPackage refuse les opérations incohérentes hors connexion et consomme la commande composite dans la transaction d’insertion. Le lecteur de retour vérifie le contrat de transport, les identités, le périmètre et les géométries avant de construire les opérations métier. Il assemble les collections mixtes en membres simples pour SpatiaLite. Le bilan signale les incohérences de filiation, de dates, de références et de révisions avant confirmation. Il est recalculé sous verrou. SQLite 925 applique ses contraintes et la fermeture du lot. Les vues et les commandes ne sont jamais importées.

Le test `qualifier_terrain_16.py` contrôle les rôles privés, le refus atomique, la réouverture, les emprises mixtes, le retour et le rejeu. Les acquisitions historiques circulent en texte sans conversion par les horloges Qt et JavaScript. Les nouvelles acquisitions utilisent six décimales UTC. Une horloge à la milliseconde fournit trois zéros finaux. Les modes hérités conservent NULL. La qualification graphique QField et la recette humaine restent distinctes des tests du fournisseur OGR.

Le banc des rapports rend les cinq modèles PDF avec le logo générique et cinq formats de logo personnalisé. Il extrait le texte des fiches avec 0, 1, 20 et 300 associations et vérifie que chaque désignation est présente une seule fois. Les rendus des fiches de désordres couvrent les observations et photographies multiples, les commentaires longs et les désordres archivés. La composition des quatre rapports de prestations et de désordres propose deux photographies par fiche, un nombre pair personnalisé ou toutes les photographies admissibles. Les registres peuvent être produits sans carte, avec une carte globale ou avec une carte par groupe terminal de 79 mm. La rotation automatique des cartes utilise les seules géométries métier et conserve le nord en haut sous 10 % de gain linéaire.

Sur une machine sans variable `DISPLAY`, les bancs QGIS Desktop utilisent `xvfb-run`. Installer `xvfb` et `xauth` sur cet environnement. Le banc des tables ouvre un profil distinct pour les statuts. Le scénario des projets vierges vérifie par défaut les dix SCR. Après une interruption locale, la variable `GEMAPI_RECETTE_SCR` permet de reprendre des codes EPSG précis séparés par des espaces. Relever les SCR effectivement vérifiés.

La CI conserve temporairement les preuves pendant 14 jours et les candidats pendant 30 jours. La publication exige la qualification technique de la révision exacte, la validation de la recette utilisateur et une autorisation explicite ([procédure](publication.md)).

Le passage de SQLite 921 à 922 porte sur les trois domaines du contrat canonique et le numéro de modèle. Les projets fictifs 921 ouverts avec une base 922 qualifiée et l’extension 0.9.57 conservent leurs couches, relations et mises en page. Leur reconstruction est inutile pour cette évolution seule. La reprise de la base professionnelle relève d’une procédure externe explicitement autorisée et qualifiée. Le widget DateTime natif peut ajuster le jour affiché lors d’un changement de mois ou d’année. La date affichée avant enregistrement reste éditable, et le catalogue refuse les dates civiles invalides.

Le passage de SQLite 922 à 923 supprime les deux dates de suivi des tronçons. Les QGZ 922 fictifs ouverts avec une base 923 et l’extension 0.9.59 conservent leurs couches, relations et mises en page. QGIS ignore les deux champs devenus absents dans les anciens formulaires et tables attributaires. La reprise de la seule base avec conservation des identités et la mise à jour de l’extension suffisent. Le format terrain 16 demeure, avec des bordereaux 923. Terminer les anciennes collectes sur leur socle de départ.

## Reprise ciblée SQLite 924 → 925

Fermer QGIS et les autres accès à la base. Exécuter depuis la révision 925 qualifiée. Choisir un chemin neuf pour la sauvegarde, de préférence hors du dossier des projets.

```bash
/usr/bin/python3 -m model.migrer_924_925 "montagny.sqlite" "sauvegarde-924.sqlite"
```

La commande vérifie l’édition, le SCR, l’empreinte du catalogue 924 et l’intégrité. Elle crée une sauvegarde cohérente sous verrou d’écriture, remplace le seul déclencheur d’attribution des cours d’eau et vérifie le catalogue 925 avant validation. Elle conserve le fichier de travail à son emplacement et garde son inode. Les QGZ et chemins relatifs restent valides. Une erreur annule la transaction.

Pour revenir à 924 avant toute nouvelle écriture, fermer tous les accès et conserver une copie du 925. Restaurer la sauvegarde avec l’API de sauvegarde SQLite dans le fichier d’origine pour conserver son inode, puis utiliser une extension 924. Un remplacement du fichier par renommage change l’identité mémorisée dans les bordereaux. Après de nouvelles écritures, une restauration de sauvegarde entraîne la perte des modifications postérieures et appelle un arbitrage préalable.

Les missions créées sur le modèle 924 au format 16 peuvent revenir vers leur base d’origine mise à niveau sur place en 925. Le bordereau, son empreinte, l’édition, l’identité du fichier, le SCR et les contrôles de concurrence restent requis. Toute autre compatibilité dépend de son contrat de mission.

## Reprise explicite de SQLite 923 vers 924 et des projets

Terminer les missions 923 sur leurs bases et extensions d’origine avant changement de modèle. Fermer les accès aux fichiers et travailler sur une sauvegarde cohérente. La commande de reprise vérifie le catalogue source qualifié, copie la base, ajoute deux colonnes facultatives, installe leurs métadonnées et index spatiaux, adapte les deux déclencheurs d’attribution et vérifie le catalogue 924 ainsi que l’intégrité. Elle conserve les autres valeurs, les rowid et les géométries existantes. Les nouvelles emprises sont NULL. Utiliser une destination neuve.

```sh
/usr/bin/python3 -m model.migrer_923_924 source-923.sqlite destination-924.sqlite
```

Dans une copie isolée du dossier du projet, placer la base reprise sous le nom attendu par le QGZ. Si les outils utilisés attendent le modèle 925, effectuer ensuite la reprise ciblée décrite ci-dessus. Spatialiser explicitement les deux couches, en créant un nouveau QGZ dans le même dossier. Les identifiants, relations, formulaires, mises en page, chemins relatifs et autres couches sont conservés. Une simple mise à jour de la base ne suffit pas à afficher les nouvelles emprises dans les anciens QGZ non spatiaux.

```sh
/usr/bin/python3 plugin/tools/projet_qgis.py --emprises --source "Projet 923.qgz" "Projet avec emprises.qgz"
```

Les emprises sont facultatives et éditables au bureau. Les missions 924/16 embarquent leurs contours en couches consultatives, filtrés par les identités patrimoniales retenues par la mission. Les fiches AH et leur contrat d’écriture terrain restent non spatiaux. Toute mission 923 doit être réintégrée avec son socle de départ. Le futur chantier raster peut récupérer les géométries de `systemes.geom` et `ah.geom` à partir des UUID sélectionnés. Une absence d’emprise demeure une valeur NULL à traiter explicitement selon le futur contrat raster.

## Pérennité d’un QGZ utilisateur au modèle courant

Les QGZ personnalisés sont des documents de travail. À modèle SQLite inchangé, la mise à jour de l’extension conserve les couches, leurs identifiants, les relations, les styles, les groupes, les configurations et les ressources propres au projet. Les protections transactionnelles s’appliquent à toutes les couches utilisant la base métier. Les corrections de présentation sont proposées dans l’actualisation explicite du QGZ.

Le menu **Actualiser le projet actuel…** permet d’analyser un QGZ enregistré. Terminer ses sessions d’édition et enregistrer les modifications en cours. L’aperçu indique les adaptations proposées, incluant la convention des longueurs au mètre entier, les personnalisations conservées et les conflits à résoudre. L’actualisation agit depuis le document destination, avec une sauvegarde à côté de l’original, suffixe `.qgz.bak`. En cas d’échec de réouverture, l’extension remet automatiquement les octets sauvegardés. Une nouvelle analyse identique conserve le fichier. Les styles, groupes, noms, jointures, champs virtuels personnels, relations personnelles, mises en page et ressources embarquées restent dans le QGZ. Une contradiction de source, de relation ou de contrainte personnalisée demande une résolution explicite. Les formulaires UI externes et les sources dont les pragmas indispensables ont été modifiés demandent un examen du projet. Les améliorations graphiques restent accessibles avec QGIS.

Le même mode est disponible dans les sources, avec QGIS fermé et une sauvegarde de travail :

```sh
/usr/bin/python3 plugin/tools/projet_qgis.py --cible --simuler /chemin/projet.qgz
/usr/bin/python3 plugin/tools/projet_qgis.py --cible --appliquer /chemin/projet.qgz
```

Le mode historique de comparaison et synchronisation entre deux projets de configuration conserve ses contrôles stricts. Pour récupérer manuellement un QGZ sauvegardé, fermer le projet et copier le fichier `*.qgz.bak` sous un nouveau nom terminé par `.qgz`, dans le même dossier. Ouvrir cette copie dans QGIS avec l’extension de l’édition correspondante, vérifier les couches, les relations et les photographies, puis lancer l’actualisation si nécessaire. Pour un QGZ perdu, ouvrir la base compatible depuis l’extension ou choisir **Créer un projet depuis une base existante…**. Le nouveau fichier reprend les identifiants canoniques des couches et relations. Les éléments personnels perdus nécessitent une sauvegarde. Aucun fichier existant n’est écrasé par la reconstruction.

Un projet dérivé peut intégrer les groupes du maître au moyen des fonctions natives QGIS. Conserver les noms des groupes référencés et la disponibilité du maître, ainsi que l’emplacement du QGZ dérivé dans le dossier métier pour les références photographiques relatives. Les relations QGIS de la sélection intégrée peuvent nécessiter l’actualisation ciblée du projet dérivé, de même que son mode transactionnel. Actualiser le maître pour les configurations de ses couches intégrées. Les groupes partiels n’offrent que les relations dont les deux couches sont présentes. Les intégrations imbriquées et les identifiants ambigus demandent un examen du maître. Les rasters locaux du projet actif sont proposés dans la préparation terrain, y compris les VRT ajoutés au dérivé.

Les mises en page automatiques gardent leur identité et suivent le périmètre patrimonial. Une copie renommée ou une création personnelle conserve son indépendance. Les mises en page automatiques dont les cadres sont déplacés ou les objets supplémentaires personnalisés gardent leur composition lors des recalages ; le cadre de carte suit toujours l’emprise métier. Renommer une copie pour figer sa composition et son cadrage, notamment avant une suppression de patrimoine ou une restauration volontaire des cartes automatiques.

Pour les QGZ 925 existants, **Actualiser le projet actuel…** harmonise aussi les widgets consultatifs, les expressions de mesure et les désignations métriques canoniques. Les valeurs numériques exactes et les expressions personnalisées sont préservées. L’aperçu signale ces dernières et indique quand le QGZ maître doit être actualisé. Le mode `--cible` de l’outil de maintenance suit les mêmes règles.

## Charte cartographique commune

La proposition `0.1.2-draft.2` est fondée sur la charte approuvée `0.1.1`, commit `555d69e090b8ec00c9effedebabd037fe2971366`. Le manifeste `plugin/charter/charter.sha256` accompagne la copie embarquée et son schéma. La composition de SEAH-Suivi filtre les familles exclues et recalcule ce manifeste. Les distributions se construisent de manière autonome.

Les nouveaux projets proposent Arial Black pour les étiquettes des patrimoines secondaires. QGIS dispose d’un repli sans sérif gras. Le Plan IGN Épuré espace les répétitions d’un même libellé à l’affichage.

Les nouveaux QGZ et missions adoptent la légende et les symboles de la charte. Dans QGIS, le menu natif **Styles** d'une couche donne accès à « Carte sombre », et pour les désordres à « Par urgence » et « Par urgence — carte sombre ». Le thème de l'interface reste indépendant du fond de carte. L'urgence provient de la dernière observation directe selon la date décroissante puis l'UUID croissant. Les missions complètes peuvent la calculer à partir des observations embarquées. Les missions sélectives conservent le rouge générique, leur historique pouvant être incomplet. Les prestations sont classées par statut dans les deux environnements.

L'action **Actualiser le projet actuel…** peut appliquer la charte aux styles et à l'organisation des couches identifiés comme standard des versions 0.9.67 et 0.9.68. Un style ou une organisation personnalisés ou d'origine incertaine sont signalés et conservés. L'actualisation est explicite avec aperçu et sauvegarde. Dans un projet dérivé, actualiser le maître. Les missions existantes restent utilisables.

L’aperçu propose également **Restaurer la configuration standard…**. Cette option rétablit les styles, les étiquettes, les classifications et l’ordre des couches métier ainsi que les mises en page automatiques gérées par l’extension. Les couches et les mises en page personnelles restent dans le QGZ. Renommer une copie d’une carte automatique avant la restauration pour conserver sa composition personnelle.

Les nouveaux projets Desktop proposent le Plan IGN Épuré, le Plan IGN raster, les orthophotographies IGN puis OpenStreetMap dans le groupe des fonds. OpenStreetMap est décoché au départ. Les étiquettes du Plan Épuré emploient la famille sans sérif du système pour éviter un téléchargement de police à l’ouverture du projet. Les rasters terrain déjà pris en charge restent au-dessus du fond et derrière les couches métier.

Pour ajouter ce fond à un maître enregistré, terminer les sessions d’édition puis choisir **Extensions → Ajouter OpenStreetMap au projet maître…**. Confirmer l’aperçu pour créer une sauvegarde et ajouter le fond sous les trois couches IGN. La commande reconnaît la source standard même après renommage. Elle accepte un groupe de fonds renommé qui contient les trois identifiants IGN. Les références des projets intégrés continuent à désigner le même maître. Ce parcours n’exécute pas la comparaison générale des fonds IGN.

Afficher les crédits lorsque la carte utilise OpenStreetMap. Les projets standards fournissent une décoration conditionnelle. Si le maître possède déjà sa propre décoration, la commande la conserve. Compléter alors les crédits dans la décoration existante et dans les mises en page personnelles qui emploient ce fond. Utiliser uniquement la consultation interactive en ligne et la mise en cache HTTP de QGIS conformément aux [conditions des tuiles OpenStreetMap](https://operations.osmfoundation.org/policies/tiles/).
