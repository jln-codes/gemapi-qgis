# GEMAPI-RECETTE-01

Gemapi-qgis 0.9.11 harmonise la consultation des prestations, précise les parcours de rattachement et distribue Montagny dans le ZIP installable. Le modèle SQLite 904, ses référentiels et les données de démonstration sont ceux de la 0.9.10.

## Consulter une prestation

Le constructeur applique une même fiche au catalogue et aux couches points, lignes et polygones. Les libellés de type, statut et intervenants sont lus depuis le catalogue de la même prestation. L’intitulé et la description gardent toute la largeur. L’intervention et les mesures utilisent deux colonnes. Les quatre vues restent en lecture seule et l’édition passe par l’extension.

Le contexte compact remonte les liens du patrimoine enregistré. Le bouton de rafraîchissement tient dans le bandeau commun aux fiches secondaires. Les quatre onglets sont Fiche, Photographies, Mesures historiques et Traçabilité. La galerie charge les miniatures à la demande, centre les images et adapte la disposition à la largeur. Les commentaires et les cas d’indisponibilité sont affichés au même endroit. Le chemin relatif reste consultable dans le formulaire natif de secours lorsque l’extension est désactivée. Les projets déjà enregistrés conservent leurs formulaires jusqu’à une reconstruction ou une synchronisation explicite.

Le constructeur patrimonial applique déjà ses formulaires aux variantes géométriques qui représentent la même table physique. Les prestations font exception avec quatre vues différentes. L’harmonisation porte sur ces quatre vues et conserve leurs styles et actions de carte.

## Créer, rattacher, transférer

- **Créer depuis cette fiche…** ouvre la création avec le parent prérempli.
- **Rattacher un objet libre…** est disponible lorsque la famille admet l’autonomie. La liste provient des lignes enregistrées sans parent. Dans le modèle 904 cela concerne les ouvrages particuliers et les équipements de mesure.
- **Transférer vers un autre patrimoine…** est accessible dans la fiche d’un objet secondaire déjà rattaché. Le dialogue présente le parent actuel et la destination proposée, les caractéristiques et référentiels, les dates, le commentaire, la validation, la géométrie et la traçabilité. Le bouton Localiser centre la carte sur l’objet.

Le transfert des sept familles secondaires écrit toutes les clés étrangères de rattachement en une seule instruction dans une transaction. Il relit le parent et la révision avant d’écrire. Les déclencheurs du modèle gèrent l’auteur, la date et la révision applicable. Les valeurs métier, les octets de géométrie, l’identité et les descendants restent ceux de l’objet transféré. Un parent identique désactive la confirmation. Si la destination est devenue indisponible ou que la révision diffère, la fiche signale l’erreur et conserve le rattachement enregistré.

Les formulaires natifs gardent leur sélection de parent à la création et leur édition des caractéristiques. Pour les sept familles secondaires, les sélecteurs d’un objet enregistré affichent le parent existant. La modification suit les commandes de rattachement ou de transfert. La sélection native des désordres et observations garde son parcours propre. Terminer l’édition native de la base avant une confirmation dans le dialogue spécialisé.

## Installer ou extraire Montagny

Installer le ZIP depuis le gestionnaire d’extensions QGIS. **Ouvrir la démo** extrait le QGZ, la base et les cinq JPEG dans un dossier temporaire, depuis une référence vérifiée. Le menu **Créer une base** génère un projet indépendant. Pour travailler durablement sur Montagny, la commande suivante extrait une copie autonome dans un dossier neuf.

```sh
/usr/bin/python3 plugin/tools/build_plugin.py --extraire dist/gemapi-qgis-0.9.11.zip --sortie audits/Montagny
```

Le constructeur canonique Linux utilise `--distribution dist` pour produire le ZIP et les notices. `--demo` reconstruit uniquement la base, le QGZ et les photos. `--archiver` permet de préparer une archive de travail autonome séparée. Les tests utilisant la démonstration extraient par défaut le ZIP ou acceptent une copie de travail via `GEMAPI_RECETTE_DIST`. Les scripts historiques QField 902 se rejouent depuis la branche expérimentale de référence. [Procédure et commandes](../demo/README.md).

## Vérifications

La recette graphique ouvre les quatre fiches réelles, vérifie la même note de lecture seule, les quatre onglets, l’absence des clés étrangères visibles et le refus d’édition. Elle ouvre la galerie, annule un transfert, confirme son changement de parent, vérifie que les champs métier restent accessibles en édition native et rattache un équipement libre. [Résultats et version du ZIP testé](recette-01/formulaires-desktop.json).

| Écran dans QGIS Desktop | Captures |
| --- | --- |
| Fiches de prestations | [Catalogue](recette-01/prestations_fiches.png) · [Points](recette-01/prestations_carte_points.png) · [Lignes](recette-01/prestations_carte_lignes.png) · [Polygones](recette-01/prestations_carte_polygones.png) |
| Photographies | [Miniatures et commentaires](recette-01/prestations_photographies.png) |
| Rattachement et transfert | [Objet libre](recette-01/rattachement-objet-libre.png) · [Parent enregistré et destination](recette-01/transfert-partie-physique.png) · [Caractéristiques en lecture seule](recette-01/caracteristiques-transfert.png) |

Le banc de rattachement compare les lignes physiques avant et après depuis une connexion indépendante. Il couvre les sept familles, les transferts au sein d’une famille de parents et entre familles, les objets libres, les propositions identiques, les destinations incompatibles ou absentes et les conflits de révision. Il compare les valeurs métier, la géométrie binaire et les descendants.

Les contrôles ciblés sous Linux couvrent les formulaires natifs et les transactions, le suivi avec plusieurs photographies et les périmètres des rapports. Le parcours Surveillance installe le ZIP dans un profil vierge, signale un désordre et relit deux observations successives et quatre photographies par une connexion indépendante. Le banc RAPPORTS-01A a généré quatre PDF pour les présélections SE et tronçon virtuel sans avertissement Poppler. L’export du dialogue QGIS a également abouti. Le scénario des photographies a produit 24 fiches et retrouvé les vingt mentions « Photographie indisponible » prévues. Des pages représentatives des fiches et du rapport synthétique ont été rendues et relues. [Résultats Surveillance](recette-01/surveillance-desktop.json) · [Export depuis QGIS Desktop](recette-01/rapports-desktop.json).

Le vérificateur de distribution extrait le ZIP dans un emplacement distinct. Il contrôle la signature du catalogue 904, les références relatives, les 184 relations, les 26 index spatiaux, l’intégrité SQLite et les cinq JPEG. La base reconstruite est identique octet pour octet à celle de la version 0.9.10.

Le dossier public a été reconstruit sous Linux depuis un clone propre des sources `9b9509a`. Le ZIP reconstruit est identique à l’archive de recette. Son SHA-256 est `53c9f724d3f9b11e213b604609ad23d343aabe240b6c0a5135c16a76f9856a3b`. Une extraction autonome, un archivage de travail et un démarrage dans un profil vierge ont été vérifiés. Le banc d’identité confirme la création du projet personnel, l’ouverture d’une base seule et le nettoyage de la démonstration temporaire après fermeture de QGIS. [ZIP installable](https://github.com/jln-codes/gemapi-qgis/blob/b985fdd/dist/gemapi-qgis-0.9.11.zip) · [Contrôles d’autonomie](recette-01/autonomie-zip.json).

La recette automatisée utilise le véritable QGIS Desktop 3.44.15 sous Linux, avec Qt hors écran pour les captures. La validation interactive de l’ergonomie sur le poste de l’utilisateur et la recette Windows restent à effectuer.

```sh
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software /usr/bin/python3 \
  plugin/tests/qualifier_recette_01.py dist/gemapi-qgis-0.9.11.zip audits/recette-011-desktop
```
