# GEMAPI-QFIELD-02B3 — Derniers correctifs ergonomiques

gemapi-qgis 0.9.20 et GEMAPI Terrain 0.1.3 utilisent le modèle SQLite 909 et le format d’échange 3. Installer les deux extensions dans QGIS. Une mission préparée avec Terrain 0.1.2 peut revenir dans Terrain 0.1.3 avec le bordereau de départ et sa base destinataire. [ZIP Desktop](../dist/gemapi-qgis-0.9.20.zip) · [ZIP Terrain](../dist-terrain/gemapi-terrain-0.1.3.zip) · [Paquet Montagny pour QField](../dist-terrain/montagny-terrain-909.zip)

## Copie permanente de Montagny

Depuis la démonstration temporaire, **Préparer un projet terrain…** propose une copie permanente. Enregistrer le QGZ et terminer les saisies avant la bascule. Choisir le dossier parent puis le nom de la copie. Si le dossier contient déjà une démonstration reconnue, choisir **Utiliser le projet existant**, **Remplacer par une nouvelle démonstration** ou **Annuler**. Réutiliser la copie existante conserve ses écritures, photographies, missions et bordereaux.

Le remplacement demande une seconde confirmation. En présence de missions, le dialogue propose de choisir une autre destination et indique comment reprendre les retours déjà en circulation. La nouvelle copie passe le contrôle SQLite et la vérification des chemins du QGZ avant publication. La précédente est déplacée intégralement dans un dossier de sauvegarde voisin. Pour réintégrer une ancienne mission, ouvrir le QGZ de cette sauvegarde. Le déplacement conserve le fichier SQLite et son identité pour les bordereaux. Une erreur de publication remet l’ancienne copie à sa place lorsque le chemin reste disponible. Sinon, le message donne l’emplacement de la sauvegarde.

La détection exige le catalogue 909, le QGZ et sa base locale attendue. Les nouvelles copies portent un marqueur associé au fichier SQLite. Les anciennes copies reconnaissables par les UUID fictifs de Montagny restent utilisables. Une copie non marquée dont une grande partie du patrimoine initial a été supprimée peut être ouverte manuellement via **Ouvrir une base**, ou conservée en choisissant une nouvelle destination. Les chemins passant par des liens symboliques et les destinations dans l’espace temporaire sont refusés.

## Saisie et validation

| Champ ou situation | Comportement |
| --- | --- |
| Technicien responsable | Le technicien actif est proposé à la création, sous Desktop et QField. Un autre responsable peut être choisi. Les prestations existantes gardent leur responsable. L’auteur terrain reste celui du bordereau. |
| Dates de prestation | Début et fin sont proposés au jour local à la création, puis restent modifiables. |
| Surveillance Desktop | Le jour local est proposé pour la date d’observation et le début du désordre. La date de fin de désordre reste facultative et vide à la création. |
| Date de prise de vue | Desktop propose la date EXIF de prise de vue quand elle est lisible, sinon le jour local. QField propose le jour local. Pour une image ancienne ajoutée dans QField, corriger la date si elle est connue. |
| Nouvelle photo terrain | La fiche est créée non validée. La validation est masquée dans QField et toute valeur envoyée par un ancien formulaire est ignorée. |
| Photo terrain existante | Les modifications de commentaire, de désignation, de date ou d’ordre conservent la validation enregistrée. Un changement du fichier ou de sa référence remet la photo en contrôle au bureau. |

Les valeurs existantes et les dates techniques de traçabilité restent régies par leur contrat actuel. Le statut de prestation reste éditable dans QField. Pour QFIELD-03, les nouvelles fiches soumises à validation partiront non validées. La révision de cette validation pour une fiche existante devra être définie pour chaque famille et les changements concernés. Une validation effectuée uniquement au bureau reste intacte lors de la réimportation d’un état déjà intégré.

## Photographies Desktop

Les galeries de prestations et d’observations ouvrent toujours la fiche de la photographie. La fiche individuelle présente une image centrée et redimensionnée, une commande **Agrandir…**, les métadonnées et la trace. Les images sont chargées à l’ouverture de l’onglet. La prévisualisation et la visionneuse demandent un décodage borné, avec l’orientation enregistrée dans le fichier. Une référence introuvable affiche un message et laisse la commande d’agrandissement indisponible. Le bandeau indique **Prestations** ou **Surveillance** selon le parent enregistré.

Les deux réserves de QFIELD-02B2 subsistent. Le modèle 909 refuse une nouvelle écriture lorsque l’auteur terrain a été désactivé. Il exige l’égalité avec l’emprise actuelle du parent lors de la première intégration d’une nouvelle capture héritée. [Qualification et limites QFIELD-02B2](GEMAPI-QFIELD-02B2.md)

## Recette

1. Dans QGIS, ouvrir Montagny temporaire, sélectionner un technicien actif et préparer une mission. À la deuxième préparation vers le même dossier, essayer **Utiliser le projet existant**. Pour tester le remplacement, confirmer puis ouvrir la sauvegarde et vérifier qu’une ancienne mission y retrouve son bordereau.
2. Importer le ZIP de la mission comme projet local dans QField. Accepter le plugin de projet pour utiliser **Depuis cet objet**. Créer une prestation en reprenant une emprise patrimoniale, vérifier les dates et choisir un autre technicien responsable. Ajouter une photo, vérifier sa date, puis enregistrer.
3. Retourner le dossier complet ou le ZIP exporté par QField. Réintégrer dans la copie Desktop qui a préparé la mission. Vérifier la photographie, l’état non validé, le technicien responsable et l’auteur terrain. Représenter le même retour pour vérifier l’absence de doublon.
4. Ouvrir une photo d’une prestation et une photo d’une observation depuis leurs galeries. Vérifier le bandeau, l’agrandissement et la traçabilité. Le paquet Montagny téléchargeable permet d’essayer la saisie. Préparer une mission avec bordereau pour la recette complète de réintégration.

## Construction et vérifications

Construction canonique sur un clone propre du commit `df5bab3` sous Ubuntu 24.04. L’empreinte des deux ZIP installés en recette correspond aux ZIP canoniques. La base 909 embarquée, les cinq originaux et le manifeste photographique sont identiques à ceux de 0.9.19. Le QGZ embarqué a été régénéré. Les trois distributions de référence et leurs empreintes sont conservées localement sous `audits/qfield-02b3/original/`.

Les tests de retour ont couvert les trois dimensions, le multipartie, les captures patrimoniales, les missions multiples, l’identité et les conflits de versions, les données manquantes, l’annulation atomique et les projets vierges EPSG:2154 et EPSG:3948. Le contrôle utilise une connexion SQLite indépendante. Un lot préparé par le code extrait du ZIP Terrain 0.1.2 a créé une prestation avec un responsable différent de l’auteur et une photo enregistrée non validée. Sa réimportation ne proposait aucune écriture. Les six tests PDF détaillés ont réussi. [Tests du retour](../plugin/tests/qualifier_qfield_02b.py)

| Distribution | SHA-256 |
| --- | --- |
| `gemapi-qgis-0.9.20.zip` | `63d81f990334fecad2113c0d4e2822964ba8494745a439b92c277c0e28098fd5` |
| `gemapi-terrain-0.1.3.zip` | `1cb335d95ff961e00ea6fcf74e7c012f759a60cad48a124c8c35713531b482ac` |
| `montagny-terrain-909.zip` | `7d39e263ab7fee6a4c8d861428e45af97604cc430a07a0d3c6c16ce8b5068918` |

### QGIS Desktop Linux

QGIS 3.44.15 avec un profil vierge, le pool par défaut et la politique habituelle de sécurité Python. La recette graphique automatisée a créé, réutilisé puis remplacé la copie permanente. Elle a contrôlé l’annulation du remplacement, le refus d’une destination arbitraire ou temporaire, la conservation de la mission et le nettoyage de la démonstration temporaire. Elle a vérifié les dates Desktop, les deux bandeaux, la visionneuse individuelle et le cas d’un fichier manquant. Les tests de non-régression ont ouvert les quatre galeries de prestations et la galerie de surveillance, déplacé le dossier de projet et contrôlé la pagination sur 2 500 références. Aucune demande d’autorisation Python n’a été observée. [Scénario graphique](../plugin/tests/qualifier_qfield_02b3.py)

[Choix de la copie Montagny](recette-qfield-02b3/choix-montagny.png) · [Photo de prestation](recette-qfield-02b3/photo-prestation.png) · [Photo d’observation](recette-qfield-02b3/photo-observation.png)

### QField Linux et Android

QField Desktop 4.4.0 a ouvert le projet sans réseau. Le scénario graphique a créé une prestation avec la géométrie d’un ouvrage particulier et proposé le technicien de la mission et les dates locales. Un autre responsable a été sélectionné et enregistré. Une image JPEG a été jointe depuis le sélecteur de fichiers, avec la date locale proposée et le champ de validation masqué. Une connexion indépendante au GeoPackage a retrouvé le responsable choisi, l’auteur terrain de départ, les deux dates de prestation et la photographie non validée. Le retour archivé proposait une prestation et une photographie, sans conflit ni anomalie. La lecture indépendante de la base Desktop a vérifié l’auteur, le responsable, la date, le commentaire, les octets du JPEG et l’origine patrimoniale de la géométrie. La réimportation a reconnu les deux écritures sans doublon.

[Technicien et dates proposés](recette-qfield-02b3/technicien-defaut.png) · [Choix du responsable](recette-qfield-02b3/choix-responsable.png) · [Photo jointe dans QField](recette-qfield-02b3/photo-jointe.png)

La recette humaine de 02B2 signalée par l’utilisateur incluait la collecte photographique et la réintégration. La version 0.1.3 reste à recetter sur Android, notamment avec l’appareil photo du téléphone.
