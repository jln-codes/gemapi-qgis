# Convention photographique des projets GEMAPI

Les nouvelles acquisitions Desktop et QField sont enregistrées sous `medias/`, à côté du projet QGIS et de la base SQLite. Chaque dossier emploie une famille technique et l’UUID d’un objet. Le dernier élément est l’UUID du fichier, suivi de l’extension de son format. Les séparateurs sont des `/`.

| Patrimoine direct ou structurant | Forme du dossier |
| --- | --- |
| Digue | `medias/digues/<digue>/` |
| Aménagement hydraulique | `medias/ah/<ah>/` |
| Section, ouvrage ou zone de stockage AH | `medias/ah/<ah>/<famille>/<composant-AH>/` |
| Cours d’eau | `medias/cours_eau/<cours-eau>/` |
| Milieu naturel | `medias/milieux_naturels/<milieu>/` |
| Composant secondaire | Dossier de son parent direct, suivi de `<famille>/<composant>/` |

Les familles de composants AH sont `ah_sections`, `ah_ouvrage` et `ah_stockage`. Les autres composants se répartissent entre `parties_physiques`, `structures_constitutives`, `ouvrages_hydrauliques`, `ouvrages_particuliers`, `equipements_mesure`, `cheminements` et `vegetation`. La digue constitue le premier niveau de classement, même lorsqu’elle appartient à un système d’endiguement.

Une prestation utilise exclusivement son patrimoine principal. Une observation directe utilise son patrimoine ; une observation sur un désordre utilise le patrimoine de ce désordre. Les associations secondaires, les sources d’emprise, les désignations libres et la proximité cartographique n’entrent pas dans le classement. Une filiation manquante ou incompatible bloque l’acquisition.

## Conservation des références

Une référence renseignée est unique. Deux acquisitions du même original produisent des références et des fichiers indépendants. Remplacer le fichier d’une fiche conserve l’UUID et les métadonnées de la fiche et attribue un nouveau chemin au fichier. Une correction descriptive ou un transfert ultérieur conserve le chemin enregistré à l’acquisition. Le retrait d’une référence conserve son fichier.

Les chemins relatifs historiques sous `photo/`, `photos/` et `medias/` restent lisibles. Montagny embarque ses originaux historiques sous `photos/`. Une copie de la démonstration conserve les références correspondantes et utilise `medias/` pour les acquisitions ultérieures. Un commentaire historique peut conserver une référence NULL. Un fichier inaccessible est signalé dans la galerie et dans le rapport. Déplacer ensemble le projet, la base et leurs dossiers de médias pour préserver la portabilité des références relatives.

## Diagnostic des références existantes

Sur une copie fictive, exécuter `python3 scripts/auditer_chemins_photographiques.py /chemin/vers/base.sqlite` avec l’environnement Python et SpatiaLite du constructeur. Le rapport JSON sur la sortie standard rapproche les références présentes des dossiers calculés à partir de la filiation actuelle. Lorsqu’il reconnaît l’UUID du fichier, il propose aussi un chemin complet. Il signale les fichiers manquants ou partagés, les collisions et les liens symboliques, relève les empreintes SHA-256 et liste les archives et bordereaux détectés dans `terrain/`. Recenser séparément les missions conservées ailleurs.

La filiation peut avoir changé depuis l’acquisition. Un écart de chemin ne suffit pas à conclure à une erreur ou à autoriser un déplacement. Le diagnostic n’écrit ni dans SQLite ni dans les médias. La convention versionnée emploie les UUID et conserve le chemin lors d’un changement de désignation. Un classement par désignation, ses règles de caractères et de collision, ainsi qu’une éventuelle procédure de sauvegarde, de déplacement et de reprise relèvent d’un arbitrage préalable. Les contrats App imposent une clé relative unique, la vérification des octets et la cohérence de l’association lors de la publication des médias ; leur stockage est indépendant de l’arborescence QGIS.

## Acquisition, missions et récupération

Desktop vérifie le format et l’empreinte des fichiers et journalise la préparation sous `medias/import-<uuid>`. La publication se fait sans écrasement par lien physique sur le même système de fichiers. **Examiner les imports interrompus** inspecte aussi les anciens journaux `photos/import-*`. La compensation concerne uniquement les fichiers du lot qui n’ont aucune référence et dont la propriété a pu être vérifiée.

Les deux éditions rattachent une photographie à une observation ou à une prestation. Le suivi d’un patrimoine ou d’un désordre passe par une observation. Sur Desktop, **Ajouter des photographies…** sélectionne des fichiers et **Retirer la référence** conserve le fichier physique. Les onglets **Photographies** et **Galerie enregistrée** donnent accès aux images selon la fiche ouverte.

Dans QField, **Enregistrer** valide la fiche seule. **Enregistrer et prendre une photo** valide la fiche puis ouvre la caméra du widget natif. Un signalement propose cette action uniquement avec une première observation. Chaque ajout a sa propre validation. Enchaîner les prises avec **Prendre une autre photo** puis **Revenir à la fiche**. Une annulation de la photo conserve les saisies déjà validées. La galerie native **Photographies** présente les images enregistrées. Pour retirer la référence, ouvrir le menu de la vignette et choisir **Supprimer l’entité** dans QField. Cette commande native correspond à **Retirer la référence** sur Desktop. Conserver les fichiers. Le retour ne purge aucun original.

QField résout la filiation depuis le catalogue de la mission, y compris les objets créés sur place. Le widget Pièce jointe crée les dossiers nécessaires lors de la première acquisition. Au retour, le lecteur vérifie les racines, familles, UUID, formats et chemins des fichiers. Les chemins absolus, remontées, liens symboliques, collisions et archives incompatibles sont refusés à l’écriture. Les JPEG et autres formats acceptés conservent leurs octets.

En mission sélective, les trois modes d’export photographique restent disponibles. Un fichier laissé au bureau garde sa référence d’origine et reste distinct d’un fichier indisponible. Pour une référence historique dont le chemin ne peut pas circuler dans le ZIP, une copie temporaire peut être désignée par un chemin UUID compatible dans la mission ; le retour garde la référence canonique initiale.


## Classement et rapports

Le tri s’effectue par date de prise de vue décroissante puis UUID croissant. Pour une date absente, substituer au seul moment du tri la date d’observation ou la date de fin de prestation. Ne pas inscrire ce repli dans les métadonnées. Le mode terrain intermédiaire privilégie le fichier disponible le plus récent de chaque fiche. Les rapports signalent les références choisies mais indisponibles.

Le détail de prestation offre zéro, une ou deux photos récentes. Le détail de désordre sélectionne à l’échelle du désordre puis replace chaque photo auprès de son observation. Les modes proposés sont aucune, N dernières, extrêmes chronologiques sans doublon et toutes.
