# Recette coordonnée 925 • gemapi-qgis 0.9.68

Préparer et réintégrer les missions au format 16 avec une base SQLite 925. Le projet, le GeoPackage et le bordereau identifient l’édition. Toute autre édition ou mission sans cette identification est refusée. Conserver la base et le bordereau de départ. Une mission 924 au format 16 peut être réintégrée sur sa base d’origine mise à niveau sur place en 925. Terminer les autres missions antérieures avec leur version de départ. Le format prend en charge les catégories de prestation et le signalement de végétation invasive.

## Préparer au bureau

1. Dans QGIS 3.44, installer le ZIP gemapi-qgis. Pour une mise à jour, désinstaller d’abord l’ancienne extension QField indépendante puis mettre à jour l’extension Desktop. Vérifier les deux commandes terrain dans **Extensions → gemapi-qgis**. Ouvrir la démonstration ou une base 925, enregistrer les modifications en cours et choisir le technicien actif.
2. Choisir **Extensions → gemapi-qgis → Préparer un projet terrain…**. Depuis la démonstration temporaire, créer une copie permanente. Conserver cette copie pendant toute la mission. Choisir un projet complet ou une sélection par objets, communes ou emprise. Vérifier les effectifs et le nombre de prestations verrouillées.
3. Conserver au bureau le dossier `terrain/` avec les bordereaux. Transmettre uniquement le ZIP de la mission. Pour essayer la collecte et le retour, préparer sa propre mission depuis la démo permanente. Les missions de test Montagny générées pendant la qualification ne sont pas distribuées.

## Collecter hors connexion

Importer le ZIP dans QField, ouvrir le projet et autoriser son extension QML de projet après vérification de sa provenance. Le groupe **Fonds de carte** propose OpenStreetMap. Ouvrir ce groupe et toucher l’œil de la couche dans la légende pour l’activer ou le désactiver. Laisser ce fond décoché hors connexion. Le contour du bassin versant est visible au départ lorsqu’il existe, même en mission sélective. Le choix du dernier fichier disponible par fiche privilégie la date de prise de vue puis, si elle manque, la date d’observation ou la fin de prestation. Les égalités sont départagées par UUID croissant.

### Depuis la carte ou une fiche

- Toucher **Ajouter · Rechercher** pour commencer depuis la carte. **Rechercher une fiche** accepte une désignation, une famille ou une date. Sur une fiche identifiée, ouvrir **Historique** pour consulter les observations et les objets liés, ou **Depuis cet objet** pour créer une fiche liée ou modifier la localisation. Le rattachement se vérifie avant la saisie.
- Choisir **Signaler un désordre**. Suivre la forme du patrimoine ou **Dessiner sur la carte** avec les outils natifs. Cocher **Première observation** si nécessaire. Une seule validation enregistre le signalement, la forme et cette observation. Annuler la création abandonne l’ensemble.
- Choisir **Consigner une observation** pour ajouter une visite ultérieure ou observer directement le patrimoine. Seule une observation patrimoniale peut avoir sa propre localisation. Une visite de désordre suit le désordre. Activer les observations localisées dans la légende pour voir les formes propres.
- Pour une prestation, choisir **Créer une prestation** et vérifier le patrimoine principal. Depuis un désordre, son lien est informatif au départ. Choisir **Suivre le patrimoine principal**, **Dessiner sur la carte** ou **Suivre les objets liés**. Les objets associés peuvent mêler désordres et composants. Cocher **Pour l’emprise** pour sélectionner les contributions. Les filtres de période et de patrimoine préservent les liens.
- Choisir Point, Ligne ou Surface pour un tracé propre. Une prestation peut combiner les dimensions. La carte regroupe les formes propres et héritées. Une nouvelle saisie dans la même dimension remplace la forme entière. **Corriger les sommets** enregistre séparément la correction lors de la validation dans l’éditeur natif.
- Les prestations dont des objets liés sont restés au bureau permettent seulement de corriger désignation, description, statut, quantité, unité et photographies. Leur emprise associative est celle du départ. Pour les autres emprises héritées, la carte suit les sources courantes.
- **Enregistrer** termine la saisie. **Enregistrer et prendre une photo** valide d’abord l’observation ou la prestation puis ouvre la caméra. Pour un signalement, la première observation reçoit la photo. Valider chaque photo, puis choisir **Prendre une autre photo** ou **Revenir à la fiche**. Annuler la photo conserve le propriétaire. Sur une fiche existante, choisir **Prendre une photo** ou consulter l’onglet **Photographies**. Le retrait d’une référence photographique conserve le fichier au bureau.
- Choisir **Ajouter un patrimoine** ou **Ajouter un composant** depuis la fiche du parent. Chaque famille apparaît une seule fois. Si plusieurs dimensions sont autorisées, choisir Point, Ligne ou Polygone dans l’étape de localisation. Dessiner avec les outils natifs puis renseigner la fiche. Pour un patrimoine admissible, **Enregistrer et ajouter une observation** ouvre la nouvelle visite pré-rattachée après l’enregistrement de la fiche. Annuler la visite conserve le patrimoine. La fermeture de l’observation retrouve son historique.
- Vérifier la date de début du suivi proposée à la création du patrimoine et la modifier si nécessaire. Laisser la fin vide ou choisir une date égale ou postérieure au début.
- Renseigner le début du désordre au plus tard à la date de sa première observation. Une visite après la fin reste possible. Si une date ou une localisation est devenue incompatible au bureau, traiter le conflit avant de reprendre le retour.
- Pour une prestation ou un désordre, choisissez la catégorie puis le type. Si vous changez de catégorie, vérifiez le nouveau type avant d’enregistrer.
- Sur une fiche de végétation, cochez **Végétation invasive** pour signaler ce caractère. Cette case est décochée à la création. Elle ne crée aucun désordre et reste indépendante du désordre « Végétation invasive ».
- À la création d’un désordre ou d’un composant secondaire, laisser la désignation vide pour la numéroter à l’enregistrement. La série dépend de la famille et du type sur la digue, l’aménagement hydraulique ou le milieu naturel. Le choix unique « Indéfini » est disponible dans toutes les catégories de désordres. Une absence de type et ce choix partagent la même série IND-1, IND-2, etc. Vous pouvez personnaliser la désignation. Un transfert ou un changement de type ultérieur ne renumérote rien.

### Consulter le suivi et les photographies

Toucher une représentation cartographique d’un désordre, d’une observation localisée ou d’une prestation ouvre sa fiche métier unique après identification. Sur la fiche d’un patrimoine ou d’un désordre, **Historique** présente les observations directes de la plus récente à la plus ancienne. Les désordres rattachés, les composants et les prestations sont distingués dans **Objets liés**. Chaque observation résume sa date, son commentaire, son urgence et les suites renseignées.

Toucher une miniature pour agrandir une photographie existante, puis revenir à la même observation dans la liste. **Photographies** ouvre directement la galerie native de la fiche. Les ajouts, consultations complètes et retraits de références photographiques restent pilotés par QField. **Modifier** ouvre la saisie habituelle. Le retour depuis la fiche, la galerie ou une saisie retrouve l’historique, y compris sa position de défilement. **Retour à la fiche** retrouve le patrimoine ou le désordre de départ.

Sur une prestation, **Objets associés** présente les liens informatifs et les contributions à l’emprise. Toucher un objet pour consulter sa fiche ; le retour retrouve la liste des associations. Les objets restés au bureau restent signalés par le verrou de la prestation. Les photographies sont dans l’onglet natif **Photographies**.

## Identifier sur la carte

Un appui identifie les entités des couches métier visibles. Le contour administratif, les communes, le bassin versant et le fond de carte s’affichent selon les choix de légende sans apparaître dans les résultats. Les digues et les tronçons sont consultables depuis la carte lorsque leur couche est visible.

Pour conserver l’échelle après identification, désactiver **Zoom automatique sur l’entité identifiée** dans les paramètres généraux de QField. Depuis une fiche identifiée, la même préférence est accessible dans **⋮ → Zoom automatique sur l’entité**.

## Réintégrer

Fermer la mission et exporter son dossier complet depuis QField. Dans le projet permanent d’origine, choisir **Extensions → gemapi-qgis → Réintégrer une collecte…** puis le dossier ou le ZIP du retour. Vérifier le bilan avant confirmation. En cas de déplacement du bordereau, fournir exclusivement celui de cette mission. Un conflit bloque le lot entier. Si un objet a changé de famille au bureau, contrôler les saisies concernées, notamment observations, photos et associations. Une fiche inchangée sans incidence sur les saisies peut rester dans la mission. Conserver le retour original et les journaux.

Après un reclassement, la photo d’une observation conservée peut suivre son observation. Pour une nouvelle observation compatible, vérifiez dans le bilan le patrimoine proposé et sa nouvelle famille avant de choisir **Confirmer la reprise et réintégrer le lot**. L’annulation conserve la collecte. Une urgence autre qu’Indéfini sur un composant, une cible incertaine ou un nouveau lien vers l’ancienne famille bloquent le lot. Gardez les fichiers terrain et faites examiner la saisie concernée avant toute nouvelle tentative.

Le technicien de terrain doit encore être actif. Un nouveau choix d’héritage exige le contrôle de la géométrie et de la filiation des sources au départ et au retour. Une correction descriptive ou photographique préserve le mode courant. Toute modification concurrente incompatible des sources d’une nouvelle emprise associative doit être résolue avant intégration. Si deux missions ont attribué le même numéro sur un même patrimoine, le retour en conflit est refusé. Personnaliser la désignation de la nouvelle fiche dans QField, conserver son UUID et réessayer.

Les nouvelles acquisitions utilisent les dossiers patrimoniaux sous `medias/`. Les projets de mission conservent les dimensions des nouvelles photos. Le réglage natif de QField limite une dimension en pixels et utilise une qualité JPEG fixe lors du redimensionnement. La taille obtenue dépend du contenu photographié.


Sur la carte, le bouton **Toutes** de la barre des extensions utilise les couches métier identifiables du projet. Basculer sur **Couche active** pour limiter l’identification à la couche choisie dans la légende ou la barre native de numérisation. Le mode **Toutes** rétablit les drapeaux initiaux. Les couches de contexte restent exclues.

Les emprises éventuelles des systèmes d’endiguement et aménagements hydrauliques sont des contours consultatifs, propres au périmètre de la mission. Les champs et droits d’édition des fiches AH sont conservés. Les emprises restent éditables uniquement sur Desktop. Une mission 923 doit être terminée sur son socle d’origine avant reprise de la base vers 925.

## Embarquer des rasters locaux (facultatif)

Dans la préparation terrain, cocher **Rasters complémentaires hors connexion**, choisir les couches locales du projet et le tampon (25 m par défaut, de 0 à 100 m). L’aperçu indique les fichiers distincts, le poids hors compression et les éventuelles lacunes de couverture. Les services distants ne sont pas proposés.

Pour un projet complet, le périmètre raster est l’union des emprises SE/AH renseignées et, selon l’édition, des autres patrimoines principaux géométriques. Une sélection d’objets utilise les emprises des racines explicitement choisies, ainsi que les géométries des autres objets choisis et de leurs descendants lorsque demandés. Une sélection de descendants ne remonte pas aux emprises de leurs parents. Pour les communes ou la vue cartographique, utiliser respectivement leur union ou l’emprise choisie. Les emprises absentes sont signalées ; aucune emprise de remplacement n’est calculée. Le tampon est appliqué dans le SCR métrique de stockage.

Les mosaïques VRT déclaratives à fenêtres explicites et tuiles GeoTIFF autonomes sont prises en charge. Le constructeur copie intégralement les seules tuiles utiles, mutualise les fichiers et conserve la grille, les bandes, les fenêtres et les valeurs NoData du VRT. Une source GeoTIFF autonome peut être copiée intégralement. Les VRT imbriqués, sources distantes, fonctions de pixels, fichiers annexes indispensables et configurations incompatibles sont signalés et omis. Les fenêtres disponibles déterminent la couverture géométrique ; le diagnostic ne garantit pas la validité de chaque pixel.

Dans QField, les rasters complémentaires se trouvent sous toutes les couches métier et au-dessus d’OpenStreetMap. Chaque couche peut être activée séparément. Dans ces missions, les communes et le contour administratif sont affichés par leurs contours afin de laisser voir les rasters et le fond sous-jacents. Les zones NoData conservent leur transparence et OpenStreetMap demeure accessible si activé et connecté. Les rasters ne sont jamais réintégrés dans la base métier. Aucun téléchargement ni dépendance envers une extension LiDAR n’est introduit.

Depuis une fiche, **Photographies** donne accès aux galeries disponibles. Les patrimoines admissibles distinguent observations directes, observations de désordres et prestations (rattachements principaux et associations informatives ou contributives). Les propriétaires restent accessibles par leurs fiches natives. Les miniatures sont chargées au défilement et les retours conservent la catégorie et la position. Les missions préparées avec 0.9.68 affichent les longueurs et repères en mètres entiers ; le GeoPackage et les échanges conservent leur précision. Les missions antérieures compatibles conservent leur interface embarquée et restent réintégrables sur leur base et modèle de départ.

### Charte cartographique 0.1.0

Les nouvelles missions utilisent les symboles et l'ordre métier de la charte commune. Les prestations sont classées par statut. Les missions complètes disposent de la représentation par urgence déterminée à partir de la dernière observation directe. Pour les missions sélectives, la représentation générique rouge est conservée, car une observation non embarquée pourrait modifier la classification. Les rasters complémentaires restent derrière le patrimoine et au-dessus du fond actif.
