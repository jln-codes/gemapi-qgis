# GEMAPI-FORMULAIRES-03 — Fiches patrimoniales, recette Windows 0.9.8

La version 0.9.8 enrichit les formulaires natifs du modèle **904 inchangé**. Elle est livrée sur development avec le [ZIP installable de recette](https://github.com/jln-codes/gemapi-qgis/blob/082f3c597e06ace0ee17e7ce6cd8b34468401cfa/dist/gemapi-qgis-0.9.8.zip) et le [QGZ](https://github.com/jln-codes/gemapi-qgis/blob/082f3c597e06ace0ee17e7ce6cd8b34468401cfa/dist/prestations_demo.qgz). La base Montagny canonique et les cinq JPEG sont conservés octet pour octet. La construction canonique Linux 0.9.8 et la recette interactive humaine restent à effectuer.

## Fiches livrées

| Famille | Présentation |
|---|---|
| SE et AH | Tableaux de bord existants conservés, statistiques et navigation incluses. |
| Digues | SE accessible, cours d’eau renseigné, linéaire du tracé propre, huit familles d’inventaire et suivi direct/indirect. Les tronçons ne contribuent pas au linéaire de la digue. |
| Sections et ouvrages AH | AH accessible, désignation existante, longueur, sept familles secondaires et suivi. Les validations et commentaires restent dans Fiche. Ouvrage AH et ouvrage hydraulique secondaire restent deux familles distinctes. |
| Stockages AH | Les trois surfaces virtuelles du modèle sont lues directement, en ha, m² et km² ; catégorie de l’AH rappelée. Six familles secondaires, sans parties physiques, et suivi. Aucun volume ajouté. |
| Sites terrestres | Racine patrimoniale, surface géométrique de présentation, ouvrages particuliers, cheminements, végétation et suivi de leurs descendants. |
| Sept familles secondaires | Fiche native et sélecteur Famille → Patrimoine conservés ; contexte ascendant compact et mesures pertinentes en lecture seule. Les dimensions déclarées sont explicitement nommées. |
| Désordres | Contexte patrimonial et onglet Historique : observations datées, observateur, désignation, urgence, évolution, suite, suite à apporter et nombre de fiches photographiques. |
| Observations et photographies | Champs natifs, urgence obligatoire « Indéfini » par défaut, contexte et galerie à la demande. Les relations directes restent accessibles. |
| prestations_fiches | Note permanente en tête, deux informations Famille / Patrimoine, contexte navigable, dates, description multiligne, galerie des deux emplacements historiques et mesures/quantités conservées. Lecture seule vérifiée. |

L’historique classe les observations de la plus récente à la plus ancienne, avec un ordre stable à date égale. Il précise « Urgence de la dernière observation » et ne transforme pas cette information en attribut du désordre. Les compteurs de désordres comprennent tous les états ; l’âge ne définit pas un état actif.

## Composants et contrats réutilisables

La solution prolonge le navigateur de texte riche Qt et l’interface de formulaire enregistrée expérimentés lors de FORMULAIRES-02. Elle ne crée pas de fenêtres de saisie indépendantes par famille. Les widgets QML, HTML et Texte n’ont pas fait l’objet d’un nouveau comparatif : le choix Qt déjà qualifié offre ici les liens, images et rafraîchissements nécessaires.

- `feature_details.py` : contrôleur générique de consultation, contexte et navigation, mesures adaptées à la dimension, synthèses et historique paginé de 25 observations.
- `photo_gallery.py` : galerie de 12 photographies par page, miniatures bornées à 250 × 150 pixels, orientation EXIF, visionneuse à la demande et accès séparé à la fiche photographique. La lecture agrandie est bornée à 2 000 × 1 600 pixels ; elle ne prétend pas afficher la résolution intégrale des très grands originaux.
- `form_layout.py` : champs natifs et disposition de prestations_fiches, expressions QGIS des deux libellés de rattachement, dates et champs multilignes. Le gabarit source contient également la disposition de consultation ; chaque construction applique le même configurateur.
- `patrimoine.py` : parent, ancêtres et descendants indexés par niveaux ; l’inventaire fournit les désignations et `v_references_photographiques` les références des fiches photo. Les deux emplacements de prestations conservent leur contrat existant, y compris les références vides.
- `admin_dashboard.indicator_card` : styles, pictogrammes, nombres et couleurs communs ; seule la largeur devient paramétrable, sans changer le rendu SE/AH.

Les connexions de synthèse sont en lecture seule et chaque lecture utilise un instantané. Le parcours descendant est limité à l’objet consulté et exclut le niveau photographique. Il déduplique les identités famille–UUID. La filiation provient des FK, jamais d’une intersection géographique. Les surfaces des stockages viennent des colonnes virtuelles 904. Les autres mesures utilisent la géométrie de stockage, indépendamment du SCR d’affichage. Les mesures d’une prestation restent ses captures historiques.

Le contexte ouvre une fiche distincte sans enregistrer le formulaire courant. Les listes éditables de Relations restent celles de FORMULAIRES-02 : enfants directs, choix d’une seule famille, création depuis le parent, rattachement existant et outils spécialisés conservés. Une synthèse agrégée n’est jamais utilisée comme liste de rattachement éditable.

## Transactions et limites de consultation

Les synthèses et galeries lisent les **données enregistrées**. Une modification dans le formulaire ne réécrit pas le contexte affiché avant COMMIT. Le bouton le rappelle ; l’arrêt d’édition programme un rafraîchissement, et une actualisation explicite reste disponible. Les changements externes nécessitent cette actualisation ou une réouverture. Les nouveaux objets obtiennent leur contexte après enregistrement. Le sélecteur natif garde son fonctionnement dans les tampons d’édition QGIS, y compris les parents non encore enregistrés pris en charge par son infrastructure existante.

La désactivation arrête les rafraîchissements et désactive les composants informatifs ouverts. Après réactivation, rouvrir ces fiches ; les nouvelles fiches utilisent le composant actif. Aucun code Python d’initialisation n’est embarqué pour ces enrichissements et aucun paramètre de confiance global n’est changé. Les actions Python historiques du projet, distinctes de l’ouverture des formulaires, ne sont pas modifiées par ce lot.

Sans extension, les synthèses et galeries enrichies sont indisponibles. La disposition native de prestations_fiches, sa note, ses deux libellés calculés et son verrouillage restent dans le QGZ. Les notices existantes du sélecteur patrimonial restent applicables aux fiches modifiables.

## Qualification automatisée

Environnement : Windows-11-10.0.26300-SP0, QGIS Desktop 3.44.13-Solothurn, Python 3.12.13, SQLite 3.53.4, SpatiaLite 5.1.0. Commandes Windows exécutées exclusivement avec cmd.exe. Le banc installe le ZIP dans un profil vierge, conserve la politique Python « Demander », déplace la démonstration et ferme QGIS par son action normale. Le processus final retourne 0.

**24 tests ciblés réussis** : compteurs comparés à un parcours indépendant des FK physiques, contrats des sept familles, absence d’imbrication et de Python d’initialisation, contrats Prestations et photographies, chronologie, galerie vide/une/multiples/pagination, référence vide, fichier absent ou illisible, images portrait/paysage. [Résultats](recette-formulaires-03/tests.txt).

Le parcours Desktop vérifie les sept familles secondaires : création native, modification du rattachement, exclusivité des FK relue par une connexion SQL indépendante, réouverture, annulation et conservation de la géométrie. Il vérifie aussi la navigation filtrée entre entités avec modification en attente puis annulation, la création d’une observation depuis un désordre, les modifications des rattachements de suivi, les rafraîchissements SE après COMMIT/ROLLBACK, la galerie et sa visionneuse, le parcours SE → Digue → Désordre → Observation → Photo, la navigation ascendante vers le SE et vers un cours d’eau, les deux libellés des 100 prestations et le refus d’édition de leur vue. Désactivation/réactivation vérifiées. **Zéro demande Python observée**. [Résultats Desktop](recette-formulaires-03/desktop.json).

Le constructeur produit des projets vierges valides avec leurs 184 relations dans EPSG:2154 et EPSG:3942 à 3950. La mesure d’un site fictif reste 50 m² après passage de l’affichage en EPSG:4326. Les ZIP reproduits sont identiques sous cet environnement Windows et le QGZ embarqué est identique au QGZ distribué. Les références photographiques retrouvent cinq fichiers présents et vingt chemins volontairement absents. Le PDF des vingt prestations concernées contient vingt mentions « Photographie indisponible ». [Contrôles de distribution et empreintes](recette-formulaires-03/distribution.json).

L’extracteur PDF Windows émet 169 avertissements « No current point in closepath » tout en retournant 0 et en fournissant le texte attendu. Le moteur PDF n’a pas été modifié. Ce contrôle textuel ne vaut pas revue visuelle exhaustive des rapports ; [journal conservé](recette-formulaires-03/extraction-pdf.txt). L’audio matériel Windows reste hors périmètre et non qualifié.

## Performances mesurées

Passages unitaires dans le même ordre de fiches, sur une machine Windows partagée. L’ouverture ci-dessous additionne construction du formulaire et traitement des événements d’affichage. La première digue inclut l’initialisation à froid. Les résultats bruts séparent construction, affichage, lecture SQL, rendu HTML, galerie et changement d’entité ; ils ne constituent pas une garantie de temps maximal.

Le scénario de charge ajoute 2 000 observations fictives : 250 à chacun des huit supports témoins (digue, section, ouvrage, stockage, site, ouvrage hydraulique secondaire, équipement et désordre). Les mêmes objets sont mesurés avant/après. La galerie témoin rassemble les cinq références existantes uniquement dans les copies de recette. Une nouvelle extraction, jamais ouverte dans QGIS, reçoit la charge pour éviter les verrous des connexions de rendu. Les premiers essais de préparation dans une base déjà ouverte ont été écartés après blocage SQLite ; aucune garantie de verrouillage n’a été désactivée.

| Fiche | 0.9.7 Montagny (s) | 0.9.8 Montagny (s) | 0.9.7 charge (s) | 0.9.8 charge (s) | Lecture SQL 0.9.8, charge (ms) |
|---|---:|---:|---:|---:|---:|
| Digue | 0.906 | 0.901 | 0.158 | 0.203 | 12.89 |
| Section AH | 0.168 | 0.249 | 0.380 | 0.223 | 6.36 |
| Ouvrage AH | 0.206 | 0.216 | 0.423 | 0.269 | 10.24 |
| Stockage AH | 0.232 | 0.236 | 0.340 | 0.206 | 10.12 |
| Site terrestre | 0.180 | 0.146 | 0.420 | 0.164 | 7.95 |
| Ouvrage hydraulique secondaire | 0.257 | 0.312 | 0.516 | 0.268 | 2.45 |
| Équipement de mesure | 0.295 | 0.393 | 0.435 | 0.307 | 2.74 |
| Désordre | 0.288 | 0.407 | 0.474 | 0.308 | 2.88 |
| Observation | 0.262 | 0.314 | 0.309 | 0.290 | 2.43 |
| Prestation en consultation | 1.334 | 0.395 | 1.100 | 0.410 | 2.48 |

La galerie des cinq photographies s’affiche en 0.232 s dans le passage final. La navigation ascendante vers le SE prend 0.244 s. Les nouvelles lectures ajoutent un coût aux fiches simples ; les valeurs mesurées ci-dessus rendent ce coût explicite. Le retrait des treize éditeurs de FK réduit le coût de la fiche Prestations. [Référence 0.9.7](recette-formulaires-03/reference-097.json) · [Mesures 0.9.8](recette-formulaires-03/desktop.json).

## Captures de QGIS Desktop réel

- [Digue](recette-formulaires-03/digues.png), [Section AH](recette-formulaires-03/ah_sections.png), [Ouvrage AH](recette-formulaires-03/ah_ouvrage.png), [Stockage AH](recette-formulaires-03/ah_stockage.png), [Site terrestre](recette-formulaires-03/sites_terrestres.png).
- [Ouvrage hydraulique secondaire](recette-formulaires-03/ouvrages_hydrauliques.png), [Équipement de mesure](recette-formulaires-03/equipements_mesure.png), [navigation vers le SE](recette-formulaires-03/navigation-unite.png).
- [Désordre et historique](recette-formulaires-03/desordre-historique.png), [Observation et galerie](recette-formulaires-03/observation-galerie.png), [visionneuse](recette-formulaires-03/visionneuse.png).
- Prestations : [avant](recette-formulaires-03/prestations-avant.png), [fiche 0.9.8](recette-formulaires-03/qgis_prestations_fiches.png).

Ces captures proviennent du parcours graphique automatisé, dans des fenêtres ordinaires de 900 × 680 pixels pour les mesures. Elles ne constituent pas une recette manuelle réalisée à la place de l’utilisateur.

## Distribution, Git et suite

Départ : development `0cda2ee`. Sources et bancs : `f9fb7df`. Les livrables et ce rapport sont enregistrés dans le commit de distribution suivant, sur development uniquement. Main et legacy ne sont pas modifiées. Le modèle, les données Montagny, les cinq JPEG, les outils spécialisés et le prototype QField restent dans leur lignée actuelle ; aucune migration physique ni intervention dans gemapi-app.

SHA-256 de Montagny : `b1106209fbe71ba26a23d717eb27fa4cbc01e5c50e1a65b7b702c8bb61122a34`.
SHA-256 du ZIP 0.9.8 : `6b4041ddfd34b97264267e2528c5a640f2da47643e29afadd34d10e2684e2065`.

Reproduire le parcours sous Windows depuis l’environnement QGIS avec `python plugin/tests/qualifier_formulaires_03.py dist/gemapi-qgis-0.9.8.zip audits/recette-03 --qgis CHEMIN_QGIS_EXE`. Le contrôle séparé s’exécute par `python plugin/tests/qualifier_distribution_03.py audits/distribution-03`. Les destinations doivent être neuves. Le banc de formulaires réutilise le lanceur et les parcours de FORMULAIRES-02 ; il ne préautorise pas les macros.

Sous Linux, construire depuis un clone propre avec `python3 plugin/tools/build_plugin.py --distribution audits/distribution-linux-098`, puis qualifier le ZIP extrait en profil vierge et le dossier déplacé avec les mêmes bancs. La réutilisation stricte de Montagny est aussi disponible via `--reference-demo dist`. Cette étape Linux n’a pas été exécutée dans ce chantier Windows ; le ZIP présent reste une distribution de recette.

La recette humaine peut maintenant juger la densité des fiches, les homonymes, le passage entre les onglets et le confort de la galerie. Les principes de contexte, filiation, consultation progressive des médias et distinction entre suivi direct/agrégé sont réutilisables sur mobile ; les composants Qt Desktop ne sont pas imposés à QField. SURVEILLANCE-01, QFIELD-02, QFIELD-03 et IMPORT-01 ne sont pas commencés. [Feuille de route actualisée](feuille-de-route.md).
