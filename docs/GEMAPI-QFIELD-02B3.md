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
