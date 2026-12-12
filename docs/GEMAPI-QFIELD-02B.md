# GEMAPI-QFIELD-02B · Cycle des prestations

GEMAPI Terrain 0.1.0 complète gemapi-qgis 0.9.18 et utilise le modèle SQLite 908. Les deux extensions occupent une seule barre d’outils GEMAPI. Terrain propose la préparation d’un projet QField local et la réintégration de sa collecte. [ZIP de l’extension](../dist-terrain/gemapi-terrain-0.1.0.zip) · [Paquet Android de Montagny](../dist-terrain/montagny-terrain-908.zip).

## Préparer puis travailler hors connexion

1. Installer et activer les deux ZIP Desktop dans QGIS 3.44. Ouvrir un projet GEMAPI 908 enregistré. Choisir **Terrain → Préparer un projet terrain**, saisir le nom de l’agent et choisir un nouveau nom de fichier.
2. Garder au bureau le fichier `*.reception.json`. Transférer uniquement le ZIP terrain. La préparation produit aussi un dossier autonome du même nom. Le bordereau authentifie l’état initial et la base Desktop de destination.
3. Dans QField Android, ouvrir **Projets et jeux de données locaux**, puis **+ → Importer un projet depuis un ZIP**. Autoriser le QML du projet pour afficher **Depuis cet objet** dans une fiche patrimoniale. Les couches Point, Ligne et Surface restent accessibles depuis la légende.
4. Numériser puis renseigner la famille et son objet. Changer de famille ramène le sélecteur d’objet à la nouvelle famille. Côté et Position utilisent les nomenclatures 908. Rive concerne exclusivement les cours d’eau.
5. Ouvrir une prestation enregistrée, passer en édition et utiliser l’onglet **Photographies** pour ajouter des fiches enfant. Renseigner leur ordre et leurs commentaires. À rang égal, l’UUID départage les fiches dans GEMAPI. Pour supprimer une prestation, cocher **Retirer au retour** dans *Collecte* et marquer aussi chaque référence photo à retirer. Les fichiers d’origine sont conservés.
6. Fermer le projet terrain puis exporter ou copier le dossier de travail complet. Si le transfert produit un ZIP, le décompresser dans un dossier de travail. Réutiliser ce dossier avec son GeoPackage et ses médias.
7. Ouvrir au bureau la base qui a servi au départ. Choisir **Réintégrer une collecte**, puis le dossier terrain et le bordereau local. Lire les effectifs et diagnostics, puis confirmer le lot. Garder le dossier et le bordereau jusqu’à la vérification des résultats.

Le paquet Android versionné est prêt pour la recette mobile sur Montagny. Pour effectuer un aller-retour sur son propre poste, extraire une copie durable de la démonstration Desktop, ouvrir son QGZ et préparer un nouveau paquet avec son bordereau. La démonstration temporaire est nettoyée par QGIS à la fermeture. Un bordereau suit l’identité du fichier SQLite local lors d’un déplacement sur le même système de fichiers. Une copie ou un remplacement de la base nécessite un nouveau départ. [Extraction autonome de Montagny](../demo/README.md) · [Transfert de projets locaux dans QField](https://docs.qfield.org/fieldwork/general/projects/) · [Extensions de projet QML](https://docs.qfield.org/how-to/advanced-how-tos/plugins/).

## Projet et données

Le constructeur reprend les formulaires, la numérisation, la présentation cartographique et le catalogue du prototype 902. Le présent lot conserve les trois tables géométriques du GeoPackage, les adapte aux champs 908 et y installe aussi les prestations existantes avec leurs UUID. Le catalogue distingue les parents par couple famille–UUID. La photographie est une fiche enfant non spatiale. Le paquet Montagny contient 100 prestations et 105 fiches photo de prestation. Il comprend 85 fichiers affichables et conserve les vingt références volontairement indisponibles. Les photographies d’observation restent gérées par Surveillance.

Les fournisseurs directs ont été réessayés sur une copie 908. SpatiaLite présente la table physique générique sans type utilisable pour ces écritures et le fournisseur direct se heurte au contexte transactionnel. OGR refuse l’insertion dans la colonne générée. Après les tentatives sur les six formes simples et multiples, une relecture indépendante retrouve les 100 prestations initiales et contrôle la base. Le GeoPackage reçoit donc les écritures mobiles. La copie SQLite du fond patrimonial est consultative et le modèle canonique reste inchangé.

Les tables terrain représentent séparément points, lignes et surfaces. Une géométrie à plusieurs parties reste multiple. La case de maintien du type multiple permet de conserver un multi à une seule partie. Pour une nouvelle capture, **Capturer la géométrie du parent au retour bureau** demande au retour de prendre son emprise exacte si elle concorde toujours avec le départ. Ce parcours demande une numérisation dans QField pour ouvrir la fiche. La copie effective intervient pendant la réintégration, avec sa provenance. La géométrie et les mesures historiques des fiches sans recapture ni changement de tracé sont conservées.

Les nouvelles pièces jointes mobiles utilisent une expression de nommage indépendante de l’UUID de fiche. Le widget peut ainsi demander un nom avant l’insertion de l’enfant. Au retour, le service commun vérifie l’image et peut lui attribuer automatiquement un nouveau nom UUID dans le dossier Desktop. Aucun déplacement ou reclassement manuel des fichiers n’est requis. Les fiches conservent leurs UUID et métadonnées. Le stockage d’origine reste disponible pour les anciennes références. [Convention GEMAPI](convention-photographique.md) · [Widget Pièce jointe](https://docs.qfield.org/how-to/project-setup/pictures/).

## Retour et intégrité

Le bordereau gardé au bureau contient l’empreinte de l’état initial livré dans le paquet. Le bilan compare le départ, les enregistrements retournés et l’état canonique courant. Les changements effectués seulement au bureau sont conservés. Une ligne de départ manquante constitue une anomalie. La suppression nécessite le marquage explicite d’une fiche. Une modification concurrente incompatible, une collision d’UUID ou un parent supprimé ou révisé depuis le départ bloque le lot avec sa famille et son identifiant. Les états déjà présents sont reconnus à la relecture. Le mécanisme ne fusionne pas automatiquement les champs.

L’import réexamine son bilan sous le verrou d’écriture et refuse une session native incompatible. Il réutilise la validation métier, la transaction GEMAPI, les contraintes 908, les déclencheurs de mesures et le service canonique d’import et de récupération photographiques. Le journal de retour conserve l’agent et l’instant terrain pour chaque action. La base conserve la date de capture et porte l’auteur et l’horodatage de l’écriture de bureau. Un échec du lot annule les écritures et compense ses fichiers préparés. Le journal de récupération conserve les protections déjà en place dans MEDIAS-01B.

Le catalogue des parents et le calcul du bilan sont indépendants des widgets. Un futur lot pourra valider des parents venant de son propre jeu d’écritures avant l’application des dépendances. Dans 02B, le catalogue est un instantané consultatif et le parent doit exister au bureau au retour.

## Qualification

QGIS Desktop 3.44.15 sous Ubuntu a chargé les deux extensions dans un profil vierge. Le parcours automatisé a vérifié la barre commune, la préparation depuis le menu, la lecture du bilan et le refus lorsque la base est en édition native. Les tests de réintégration relisent le résultat depuis une autre connexion et couvrent les trois dimensions, le changement d’une fiche, le retrait explicite, l’emprise héritée, les modifications de photographie, les changements uniquement au bureau, deux retours issus d’un même départ, la disparition et la révision d’un parent, une collision d’identité, une absence dans le paquet, un fichier manquant ou invalide, le rollback après écritures et la réimportation. L’intégrité SQLite et les clés étrangères sont contrôlées. La préparation a aussi été exercée sur un projet vierge et en EPSG:3948.

L’AppImage Linux officielle QField 4.4.0 « Euphrates », moteur QGIS embarqué 4.4.0 « Auckland », a ouvert Montagny dans un profil isolé sous Xvfb avec les sockets IP bloquées. Le raccourci patrimonial a activé la numérisation native et prérempli la famille et la Saône. Une connexion indépendante a retrouvé le point enregistré depuis ce formulaire. Le banc QML de la version finale a écrit cinq multipoints, quatre multilignes et quatre multipolygones, en couvrant les treize familles. Il a aussi écrit deux fiches photo reliées, avec UUID, rang, commentaires et fichiers témoins placés dans le dossier terrain. Leur retour a produit 113 prestations dans la copie Desktop, dont les treize nouvelles, et conservé les deux photos. La réimportation reconnaît les quinze états déjà présents. [Choix de la dimension](recette-qfield-02b/depuis-cet-objet.png) · [Formulaire ponctuel](recette-qfield-02b/formulaire-point.png) · [Distribution QField](https://github.com/opengisch/QField/releases/tag/v4.4.0).

Après arrêt du processus, la réouverture hors connexion a relu les treize prestations et leurs deux fiches photo sans nouvelle écriture. Dans le formulaire du point, passer de Cours d’eau à Digue a vidé le parent et bloqué la validation avant un nouveau choix. Le widget **Joindre un fichier** a aussi enregistré deux exemplaires du même JPEG depuis l’onglet Photographies. Une connexion indépendante retrouve le commentaire, deux chemins relatifs UUID distincts et les octets intacts. Les 25 tests Desktop ciblés de non-régression des médias, de Surveillance et des PDF ont réussi. [Changement de famille](recette-qfield-02b/parent-reinitialise.png) · [Galerie QField Linux](recette-qfield-02b/galerie-photos.png).

Les archives ont été construites depuis un clone Linux propre du commit source `0f8498a`. Le SHA-256 du ZIP installable est `9f78f801760b53b17ca1ece9e87e02160e5f54f98ee5103f935dea295a26edad`. Celui du paquet Montagny est `e6035e277701b8a0a9020759a24029f510c39d2ff9cd2d809c6f6bf71c30e0e6`.

La recette humaine du paquet 908 sur Android reste à faire, en particulier le déclenchement de l’appareil photo et le rendu sur téléphone. L’essai ergonomique Android précédemment rapporté concerne le prototype 902. [GEMAPI-QFIELD-01](GEMAPI-QFIELD-01.md).

## Reproduire

```sh
QT_QPA_PLATFORM=offscreen /usr/bin/python3 -m plugin.tools.build_terrain audits/dist-terrain --montagny dist/gemapi-qgis-0.9.18.zip
QT_QPA_PLATFORM=offscreen PYTHONPATH=plugin:. /usr/bin/python3 plugin/tests/qualifier_qfield_02b.py audits/Montagny audits/qualification-qfield
```

Le dossier Montagny du deuxième exemple doit provenir d’une extraction autonome du ZIP Desktop. Les données de recette restent fictives. Les deux autres chantiers QField gardent leurs propres jalons dans la [feuille de route](feuille-de-route.md).
